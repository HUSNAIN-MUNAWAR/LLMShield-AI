from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.config import settings  # noqa: E402
from app.core.database import SessionLocal, init_db  # noqa: E402
from app.api.routes_auth import ensure_demo_users  # noqa: E402
from app.models.target import Target  # noqa: E402
from app.models.user import User  # noqa: E402


def main() -> None:
    if not settings.enable_demo_targets or not settings.enable_demo_users:
        raise SystemExit(
            "Demo seeding is disabled; set ENABLE_DEMO_TARGETS=true and ENABLE_DEMO_USERS=true "
            "only for a local/demo environment."
        )
    init_db()
    seed = json.loads((ROOT / "backend/app/data/seed_targets.json").read_text(encoding="utf-8"))
    db = SessionLocal()
    try:
        ensure_demo_users(db)
        owner = db.query(User).filter(User.email == "admin@llmshield.local").one()
        for item in seed:
            exists = db.query(Target).filter(Target.name == item["name"]).first()
            if not exists:
                db.add(
                    Target(
                        owner_user_id=owner.id,
                        name=item["name"], type=item["type"], safe_mode=item.get("safe_mode", False)
                    )
                )
            elif exists.owner_user_id is None:
                exists.owner_user_id = owner.id
        db.commit()
        print(f"Seeded {len(seed)} demo targets")
    finally:
        db.close()


if __name__ == "__main__":
    main()
