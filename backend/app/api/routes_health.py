from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "llmshield-ai"}


@router.get("/ready")
def readiness() -> dict[str, str]:
    return {"status": "ready", "service": "llmshield-ai"}
