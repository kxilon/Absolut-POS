# app/routers/buildings.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_api_key
from app.models.models import Building
from app.schemas.schemas import BuildingOut, BuildingCreate

router = APIRouter(prefix="/buildings", tags=["buildings"])


@router.get("/", response_model=list[BuildingOut], summary="Список всех зданий")
def list_buildings(
    db: Session = Depends(get_db),
    api_key: str = Depends(get_api_key),
):
    return db.query(Building).all()


@router.get("/{building_id}", response_model=BuildingOut, summary="Здание по ID")
def get_building(
    building_id: int,
    db: Session = Depends(get_db),
    api_key: str = Depends(get_api_key),
):
    building = db.get(Building, building_id)
    if not building:
        raise HTTPException(status_code=404, detail="Здание не найдено")
    return building


@router.post("/", response_model=BuildingOut, status_code=201, summary="Создать здание")
def create_building(
    data: BuildingCreate,
    db: Session = Depends(get_db),
    api_key: str = Depends(get_api_key),
):
    building = Building(**data.model_dump())
    db.add(building)
    db.commit()
    db.refresh(building)
    return building
