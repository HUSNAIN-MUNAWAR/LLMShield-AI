from fastapi import APIRouter, Depends, HTTPException
from app.api.deps import get_current_user
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.finding import Finding
from app.models.scan import Scan
from app.models.user import User
from app.schemas.finding import FindingRead

router = APIRouter(prefix="/findings", tags=["findings"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[FindingRead])
def list_findings(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> list[Finding]:
    return list(
        db.query(Finding)
        .join(Scan, Finding.scan_id == Scan.id)
        .filter(Scan.owner_user_id == user.id)
        .order_by(Finding.created_at.desc())
        .limit(200)
        .all()
    )


@router.get("/{finding_id}", response_model=FindingRead)
def get_finding(
    finding_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> Finding:
    finding = (
        db.query(Finding)
        .join(Scan, Finding.scan_id == Scan.id)
        .filter(Finding.id == finding_id, Scan.owner_user_id == user.id)
        .first()
    )
    if not finding:
        raise HTTPException(status_code=404, detail="Finding not found")
    return finding
