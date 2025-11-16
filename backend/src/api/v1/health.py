from fastapi import APIRouter


router = APIRouter(tags=["Здоровье сервиса"])


@router.get(
    "/health",
    description="Проверка работы сервиса."
)
async def health_endpoint() -> dict[str, bool]:
    return {"healthy": True}
