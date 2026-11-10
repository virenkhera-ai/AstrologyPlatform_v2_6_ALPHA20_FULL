from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator
from datetime import datetime

class ConsultantCreate(BaseModel):
    slug: str = Field(min_length=2, max_length=80, pattern=r"^[a-z0-9-]+$")
    display_name: str = Field(min_length=2, max_length=120)
    profile_image_url: str | None = None
    role_label: str = Field(min_length=2, max_length=120)
    specialization: str = Field(min_length=2, max_length=180)
    description: str = ""
    language_codes: str = "hi,en"
    system_instructions: str = ""
    knowledge_config: str = "{}"
    model_policy: str = "balanced"
    is_active: bool = False

class ConsultantOut(ConsultantCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int

class PlanCreate(BaseModel):
    code: str = Field(min_length=2, max_length=40)
    display_name: str = Field(min_length=2, max_length=100)
    price_paise: int = Field(gt=0)
    paid_credits: int = Field(gt=0)
    bonus_credits: int = Field(ge=0)
    validity_days: int = Field(default=30, ge=1, le=31)
    is_active: bool = True

class PlanOut(PlanCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class KnowledgeDocumentCreate(BaseModel):
    title: str = Field(min_length=3, max_length=180)
    source_label: str = Field(default="admin-authored", max_length=240)
    language_code: str = Field(default="en", pattern=r"^(hi|en|hinglish|ta|te|kn)$")
    content: str = Field(min_length=80, max_length=50000)

class KnowledgeDocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    consultant_id: int
    title: str
    source_label: str
    language_code: str
    status: str
    content_sha256: str


class PromotionalOfferCreate(BaseModel):
    code: str = Field(min_length=2, max_length=40, pattern=r"^[A-Z0-9_-]+$")
    title: str = Field(min_length=3, max_length=140)
    description: str = Field(default="", max_length=500)
    plan_id: int | None = Field(default=None, gt=0)
    discount_percent: int = Field(default=0, ge=0, le=100)
    discount_paise: int = Field(default=0, ge=0)
    bonus_credits: int = Field(default=0, ge=0)
    starts_at: datetime
    ends_at: datetime
    is_active: bool = True

    @model_validator(mode="after")
    def validate_offer(self):
        if self.ends_at <= self.starts_at:
            raise ValueError("Offer end must be after start")
        if self.discount_percent and self.discount_paise:
            raise ValueError("Use either percent or fixed discount, not both")
        if not (self.discount_percent or self.discount_paise or self.bonus_credits):
            raise ValueError("Offer must provide a discount or bonus credits")
        return self

class PromotionalOfferOut(PromotionalOfferCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
