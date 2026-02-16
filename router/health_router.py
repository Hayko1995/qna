from fastapi import APIRouter

router = APIRouter(tags=["Bot APIs"])


@router.get("/health")
async def health_check() -> dict:
    try:
        return {"status": "ok"}
    except (TypeError, KeyError, RuntimeError, ValueError) as exc:
        return {"status": "error"}
