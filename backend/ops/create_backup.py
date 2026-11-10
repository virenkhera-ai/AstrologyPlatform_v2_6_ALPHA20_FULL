#!/usr/bin/env python3
"""Create a consistent database backup. Restore is intentionally a separate, manual operation."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

def main() -> int:
    parser = argparse.ArgumentParser(description="Create a database backup and SHA-256 manifest.")
    parser.add_argument("--output", required=True, help="New backup file path; existing files are never overwritten.")
    args = parser.parse_args()
    database_url = os.getenv("DATABASE_URL", "")
    if not database_url:
        parser.error("DATABASE_URL must be configured")
    output = Path(args.output).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    manifest = output.with_suffix(output.suffix + ".manifest.json")
    if output.exists() or manifest.exists():
        parser.error("Backup output or manifest already exists; choose a new path")
    partial = output.with_suffix(output.suffix + ".partial")
    try:
        if database_url.startswith("sqlite"):
            raw_path = database_url.split("///", 1)[-1]
            source = Path(raw_path).expanduser()
            if not source.is_absolute():
                source = (Path.cwd() / source).resolve()
            if not source.is_file():
                parser.error(f"SQLite database file not found: {source}")
            src = sqlite3.connect(f"file:{source}?mode=ro", uri=True)
            dst = sqlite3.connect(partial)
            try:
                src.backup(dst)
                dst.execute("PRAGMA integrity_check")
                result = dst.execute("PRAGMA integrity_check").fetchone()
                if not result or result[0] != "ok":
                    raise RuntimeError("SQLite backup integrity check failed")
            finally:
                dst.close()
                src.close()
            db_type = "sqlite"
        elif database_url.startswith(("postgresql://", "postgresql+")):
            pg_dump = shutil.which("pg_dump")
            if not pg_dump:
                raise RuntimeError("pg_dump is required for PostgreSQL backups")
            parsed = urlsplit(database_url.replace("postgresql+psycopg://", "postgresql://").replace("postgresql+psycopg2://", "postgresql://"))
            safe_url = urlunsplit((parsed.scheme, parsed.netloc, parsed.path, parsed.query, ""))
            env = os.environ.copy()
            env["PGPASSWORD"] = parsed.password or env.get("PGPASSWORD", "")
            host = parsed.hostname or ""
            if parsed.port:
                host = f"{host}:{parsed.port}"
            if parsed.username:
                host = f"{parsed.username}@{host}"
            safe_url = urlunsplit((parsed.scheme, host, parsed.path, parsed.query, ""))
            subprocess.run([pg_dump, "--format=custom", "--no-owner", "--file", str(partial), safe_url],
                           check=True, env=env, capture_output=True, text=True)
            db_type = "postgresql"
        else:
            raise RuntimeError("Unsupported DATABASE_URL scheme")
        digest = hashlib.sha256(partial.read_bytes()).hexdigest()
        partial.replace(output)
        metadata = {
            "database_type": db_type,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "backup_file": output.name,
            "size_bytes": output.stat().st_size,
            "sha256": digest,
            "restore_tested": False
        }
        manifest.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
        print(json.dumps(metadata, indent=2))
        return 0
    except Exception:
        if partial.exists():
            partial.unlink()
        raise

if __name__ == "__main__":
    raise SystemExit(main())
