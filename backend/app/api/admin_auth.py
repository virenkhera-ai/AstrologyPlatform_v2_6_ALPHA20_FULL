from __future__ import annotations
import hashlib, hmac, json, os, secrets
from datetime import timedelta, timezone
from fastapi import APIRouter, Depends, Header, HTTPException, Request
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models import AdminUser, AdminSession, AdminRole, AdminAuditLog, now_utc

router = APIRouter(prefix="/api/v1/admin/auth", tags=["admin-auth"])
ROLE_DEFAULTS = {
    "SUPER_ADMIN": ["*"],
    "OPERATIONS": ["dashboard.read","customers.read","customers.support","consultants.read","consultants.manage","payments.read","plans.read","plans.manage","offers.read","workers.read"],
    "FINANCE": ["dashboard.read","payments.read","payments.refund","consultants.read","plans.read","offers.read"],
    "MARKETING": ["dashboard.read","marketing.manage","offers.read","offers.manage"],
    "SUPPORT": ["dashboard.read","customers.read","customers.support","consultants.read","plans.read","offers.read"],
}

def _password_hash(password: str, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 310000)
    return f"pbkdf2_sha256$310000${salt.hex()}${digest.hex()}"

def _verify_password(password: str, encoded: str) -> bool:
    try:
        algo, rounds, salt_hex, digest_hex = encoded.split("$")
        if algo != "pbkdf2_sha256" or int(rounds) != 310000: return False
        candidate = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), int(rounds)).hex()
        return hmac.compare_digest(candidate, digest_hex)
    except Exception:
        return False

def seed_admin_configuration(db: Session) -> None:
    for code, perms in ROLE_DEFAULTS.items():
        role = db.scalar(select(AdminRole).where(AdminRole.code == code))
        if not role:
            db.add(AdminRole(code=code, display_name=code.replace("_"," ").title(), permissions_json=json.dumps(perms), is_system=True, is_active=True))
        elif role.is_system:
            role.permissions_json = json.dumps(perms)
    db.commit()
    email, password = os.getenv("ADMIN_BOOTSTRAP_EMAIL"), os.getenv("ADMIN_BOOTSTRAP_PASSWORD")
    if email and password and not db.scalar(select(AdminUser).where(AdminUser.email == email.lower())):
        role = db.scalar(select(AdminRole).where(AdminRole.code == "SUPER_ADMIN"))
        db.add(AdminUser(email=email.lower(), full_name="Primary Administrator", password_hash=_password_hash(password), role_id=role.id, is_active=True))
        db.commit()

def get_admin(authorization: str | None = Header(default=None), db: Session = Depends(get_db)) -> tuple[AdminUser, AdminRole, AdminSession]:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Admin bearer token required")
    token = authorization[7:].strip()
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    session = db.scalar(select(AdminSession).where(AdminSession.token_hash == token_hash))
    if not session or session.revoked_at or (session.expires_at.replace(tzinfo=timezone.utc) if session.expires_at.tzinfo is None else session.expires_at) <= now_utc():
        raise HTTPException(401, "Admin session expired or revoked")
    user = db.get(AdminUser, session.admin_user_id)
    if not user or not user.is_active:
        raise HTTPException(401, "Admin account unavailable")
    role = db.get(AdminRole, user.role_id)
    if not role or not role.is_active:
        raise HTTPException(403, "Admin role unavailable")
    return user, role, session

def require_permission(permission: str):
    def dependency(admin=Depends(get_admin)):
        user, role, session = admin
        perms = json.loads(role.permissions_json or "[]")
        if "*" not in perms and permission not in perms:
            raise HTTPException(403, "Insufficient admin permission")
        return admin
    return dependency

class LoginInput(BaseModel):
    email: str = Field(min_length=5, max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=12, max_length=256)

class AdminCreateInput(BaseModel):
    email: str = Field(min_length=5, max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    full_name: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=12, max_length=256)
    role_code: str = Field(min_length=3, max_length=40)

@router.post("/login")
def login(payload: LoginInput, request: Request, db: Session = Depends(get_db)):
    user = db.scalar(select(AdminUser).where(AdminUser.email == str(payload.email).lower()))
    if not user or not user.is_active or not _verify_password(payload.password, user.password_hash):
        db.add(AdminAuditLog(actor=str(payload.email).lower(), role_code="UNKNOWN", action="ADMIN_LOGIN", resource_type="SESSION", outcome="DENIED", ip_address=request.client.host if request.client else None, details_json="{}"))
        db.commit()
        raise HTTPException(401, "Invalid admin credentials")
    token = secrets.token_urlsafe(48)
    session = AdminSession(admin_user_id=user.id, token_hash=hashlib.sha256(token.encode()).hexdigest(), expires_at=now_utc()+timedelta(hours=8))
    user.last_login_at = now_utc()
    db.add(session)
    db.add(AdminAuditLog(actor=user.email, role_code=db.get(AdminRole,user.role_id).code, action="ADMIN_LOGIN", resource_type="SESSION", outcome="SUCCESS", ip_address=request.client.host if request.client else None, details_json="{}"))
    db.commit()
    return {"access_token": token, "token_type":"bearer", "expires_in": 28800, "admin":{"id":user.id,"email":user.email,"full_name":user.full_name}}

@router.get("/me")
def me(admin=Depends(get_admin)):
    user, role, _ = admin
    return {"id":user.id,"email":user.email,"full_name":user.full_name,"role":role.code,"permissions":json.loads(role.permissions_json or "[]")}

@router.post("/logout")
def logout(admin=Depends(get_admin), db: Session = Depends(get_db)):
    user, role, session = admin
    session.revoked_at = now_utc()
    db.add(AdminAuditLog(actor=user.email, role_code=role.code, action="ADMIN_LOGOUT", resource_type="SESSION", outcome="SUCCESS", details_json="{}"))
    db.commit()
    return {"status":"logged_out"}

@router.post("/users", status_code=201)
def create_admin(payload: AdminCreateInput, request: Request, admin=Depends(require_permission("admins.manage")), db: Session = Depends(get_db)):
    actor, actor_role, _ = admin
    email = str(payload.email).lower()
    if db.scalar(select(AdminUser).where(AdminUser.email == email)):
        raise HTTPException(409, "Admin email already exists")
    role = db.scalar(select(AdminRole).where(AdminRole.code == payload.role_code.upper(), AdminRole.is_active.is_(True)))
    if not role:
        raise HTTPException(404, "Admin role not found")
    item = AdminUser(email=email, full_name=payload.full_name, password_hash=_password_hash(payload.password), role_id=role.id, is_active=True)
    db.add(item); db.flush()
    db.add(AdminAuditLog(actor=actor.email, role_code=actor_role.code, action="ADMIN_CREATED", resource_type="ADMIN_USER", resource_id=str(item.id), outcome="SUCCESS", ip_address=request.client.host if request.client else None, details_json=json.dumps({"role":role.code})))
    db.commit()
    return {"id":item.id,"email":item.email,"full_name":item.full_name,"role":role.code}


class AdminStatusInput(BaseModel):
    is_active: bool

@router.get("/users")
def list_admin_users(admin=Depends(require_permission("admins.manage")), db: Session = Depends(get_db)):
    rows = db.scalars(select(AdminUser).order_by(AdminUser.email)).all()
    result = []
    for item in rows:
        role = db.get(AdminRole, item.role_id)
        result.append({"id": item.id, "email": item.email, "full_name": item.full_name,
                       "role": role.code if role else None, "is_active": item.is_active,
                       "created_at": item.created_at, "last_login_at": item.last_login_at})
    return result

@router.get("/roles")
def list_admin_roles(admin=Depends(require_permission("admins.manage")), db: Session = Depends(get_db)):
    rows = db.scalars(select(AdminRole).where(AdminRole.is_active.is_(True)).order_by(AdminRole.code)).all()
    return [{"id": r.id, "code": r.code, "display_name": r.display_name,
             "permissions": json.loads(r.permissions_json or "[]"), "is_system": r.is_system}
            for r in rows]

@router.patch("/users/{admin_user_id}/status")
def set_admin_user_status(admin_user_id: int, payload: AdminStatusInput, request: Request,
                           admin=Depends(require_permission("admins.manage")), db: Session = Depends(get_db)):
    actor, actor_role, _ = admin
    target = db.get(AdminUser, admin_user_id)
    if not target:
        raise HTTPException(404, "Admin user not found")
    if target.id == actor.id and not payload.is_active:
        raise HTTPException(409, "You cannot deactivate your own account")
    target_role = db.get(AdminRole, target.role_id)
    if target_role and target_role.code == "SUPER_ADMIN" and not payload.is_active:
        active_superadmins = db.query(AdminUser).join(AdminRole, AdminUser.role_id == AdminRole.id).filter(
            AdminRole.code == "SUPER_ADMIN", AdminUser.is_active.is_(True)).count()
        if active_superadmins <= 1:
            raise HTTPException(409, "At least one active Super Admin must remain")
    target.is_active = payload.is_active
    if not payload.is_active:
        for sess in db.scalars(select(AdminSession).where(AdminSession.admin_user_id == target.id, AdminSession.revoked_at.is_(None))).all():
            sess.revoked_at = now_utc()
    db.add(AdminAuditLog(actor=actor.email, role_code=actor_role.code, action="ADMIN_STATUS_CHANGED",
                         resource_type="ADMIN_USER", resource_id=str(target.id), outcome="SUCCESS",
                         ip_address=request.client.host if request.client else None,
                         details_json=json.dumps({"is_active": payload.is_active})))
    db.commit()
    return {"id": target.id, "is_active": target.is_active}


class CustomRoleInput(BaseModel):
    code: str = Field(min_length=3, max_length=40, pattern=r"^[A-Z][A-Z0-9_]+$")
    display_name: str = Field(min_length=2, max_length=100)
    permissions: list[str] = Field(min_length=1, max_length=40)

    @field_validator("permissions")
    @classmethod
    def validate_permissions(cls, values):
        allowed = {
            "dashboard.read", "customers.read", "customers.support",
            "consultants.read", "consultants.manage", "payments.read", "payments.refund",
            "plans.read", "plans.manage", "offers.read", "offers.manage",
            "marketing.manage", "audit.read", "admins.manage", "workers.read",
        }
        if not values or set(values) - allowed:
            raise ValueError("Unknown or empty permission set")
        return sorted(set(values))

ALLOWED_PERMISSION_CODES = {
    "dashboard.read", "customers.read", "customers.support",
    "consultants.read", "consultants.manage", "payments.read", "payments.refund",
    "plans.read", "plans.manage", "offers.read", "offers.manage",
    "marketing.manage", "audit.read", "admins.manage", "workers.read",
}

@router.post("/roles", status_code=201)
def create_custom_role(payload: CustomRoleInput, request: Request,
                       admin=Depends(require_permission("admins.manage")),
                       db: Session = Depends(get_db)):
    actor, actor_role, _ = admin
    code = payload.code.upper()
    if code in ROLE_DEFAULTS:
        raise HTTPException(409, "Reserved system role code")
    if db.scalar(select(AdminRole).where(AdminRole.code == code)):
        raise HTTPException(409, "Role code already exists")
    permissions = sorted(set(payload.permissions))
    invalid = set(permissions) - ALLOWED_PERMISSION_CODES
    if invalid:
        raise HTTPException(422, "Unknown permission code")
    role = AdminRole(code=code, display_name=payload.display_name.strip(),
                     permissions_json=json.dumps(permissions), is_system=False, is_active=True)
    db.add(role); db.flush()
    db.add(AdminAuditLog(actor=actor.email, role_code=actor_role.code,
        action="ADMIN_ROLE_CREATED", resource_type="ADMIN_ROLE", resource_id=str(role.id),
        outcome="SUCCESS", ip_address=request.client.host if request.client else None,
        details_json=json.dumps({"permissions": permissions})))
    db.commit()
    return {"id": role.id, "code": role.code, "display_name": role.display_name,
            "permissions": permissions, "is_system": False}

@router.put("/roles/{role_id}")
def update_custom_role(role_id: int, payload: CustomRoleInput, request: Request,
                       admin=Depends(require_permission("admins.manage")),
                       db: Session = Depends(get_db)):
    actor, actor_role, _ = admin
    role = db.get(AdminRole, role_id)
    if not role:
        raise HTTPException(404, "Role not found")
    if role.is_system or role.code in ROLE_DEFAULTS:
        raise HTTPException(409, "System roles cannot be edited")
    if payload.code.upper() != role.code:
        if db.scalar(select(AdminRole).where(AdminRole.code == payload.code.upper())):
            raise HTTPException(409, "Role code already exists")
        role.code = payload.code.upper()
    permissions = sorted(set(payload.permissions))
    if set(permissions) - ALLOWED_PERMISSION_CODES:
        raise HTTPException(422, "Unknown permission code")
    role.display_name = payload.display_name.strip()
    role.permissions_json = json.dumps(permissions)
    db.add(AdminAuditLog(actor=actor.email, role_code=actor_role.code,
        action="ADMIN_ROLE_UPDATED", resource_type="ADMIN_ROLE", resource_id=str(role.id),
        outcome="SUCCESS", ip_address=request.client.host if request.client else None,
        details_json=json.dumps({"permissions": permissions})))
    db.commit()
    return {"id": role.id, "code": role.code, "display_name": role.display_name,
            "permissions": permissions, "is_system": False}
