from fastapi import FastAPI
from app.routers import organizations, buildings, activities

app = FastAPI(
    title="Справочник организаций",
    description="REST API для справочника организаций, зданий и видов деятельности.",
    version="1.0.0",
)

app.include_router(organizations.router)
app.include_router(buildings.router)
app.include_router(activities.router)


@app.get("/", tags=["health"])
def root():
    return {
        "status": "ok",
        "message": "Справочник организаций работает. Документация: /docs"
    }
