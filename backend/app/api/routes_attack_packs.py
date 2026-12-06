from fastapi import APIRouter, Depends
from app.api.deps import get_current_user

from app.services.attack_pack_loader import AttackPackLoader

router = APIRouter(
    prefix="/attack-packs", tags=["attack-packs"], dependencies=[Depends(get_current_user)]
)


@router.get("")
def list_attack_packs() -> list[dict]:
    return AttackPackLoader().summaries()
