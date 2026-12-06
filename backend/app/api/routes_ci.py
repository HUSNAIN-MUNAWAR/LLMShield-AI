from fastapi import APIRouter, Depends
from app.api.deps import get_current_user

router = APIRouter(prefix="/ci", tags=["ci"], dependencies=[Depends(get_current_user)])


@router.post("/run")
def ci_run() -> dict[str, str]:
    return {
        "status": "available",
        "command": "python -m app.services.ci_runner --target mock-unsafe",
    }
