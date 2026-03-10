import math
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.security import get_api_key
from app.models.models import Organization, Building, Activity, Phone
from app.schemas.schemas import OrganizationOut, OrganizationCreate, RadiusSearch, RectangleSearch


router = APIRouter(prefix="/organizations", tags=["organizations"])


def _get_all_child_ids(db: Session, activity_id: int) -> list[int]:
    result = [activity_id]
    children = db.query(Activity).filter(Activity.parent_id == activity_id).all()
    for child in children:
        result.extend(_get_all_child_ids(db, child.id))
    return result


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    return R * 2 * math.asin(math.sqrt(a))



@router.get("/", response_model=list[OrganizationOut], summary="Список всех организаций")
def list_organizations(
    db: Session = Depends(get_db),
    api_key: str = Depends(get_api_key),
):
    return db.query(Organization).options(
        joinedload(Organization.building),
        joinedload(Organization.phones),
        joinedload(Organization.activities),
    ).all()


@router.get("/by-building/{building_id}", response_model=list[OrganizationOut],
            summary="Организации в конкретном здании")
def organizations_by_building(
    building_id: int,
    db: Session = Depends(get_db),
    api_key: str = Depends(get_api_key),
):
    return db.query(Organization).filter(
        Organization.building_id == building_id
    ).options(
        joinedload(Organization.building),
        joinedload(Organization.phones),
        joinedload(Organization.activities),
    ).all()


@router.get("/by-activity/{activity_id}", response_model=list[OrganizationOut],
            summary="Организации по виду деятельности (с учётом дерева)")
def organizations_by_activity(
    activity_id: int,
    db: Session = Depends(get_db),
    api_key: str = Depends(get_api_key),
):
    activity = db.get(Activity, activity_id)
    if not activity:
        raise HTTPException(status_code=404, detail="Вид деятельности не найден")

    all_ids = _get_all_child_ids(db, activity_id)

    return db.query(Organization).filter(
        Organization.activities.any(Activity.id.in_(all_ids))
    ).options(
        joinedload(Organization.building),
        joinedload(Organization.phones),
        joinedload(Organization.activities),
    ).all()


@router.get("/search", response_model=list[OrganizationOut],
            summary="Поиск организаций по названию")
def search_organizations(
    name: str = Query(..., min_length=1, description="Часть названия организации"),
    db: Session = Depends(get_db),
    api_key: str = Depends(get_api_key),
):
    return db.query(Organization).filter(
        Organization.name.ilike(f"%{name}%")
    ).options(
        joinedload(Organization.building),
        joinedload(Organization.phones),
        joinedload(Organization.activities),
    ).all()


@router.post("/in-radius", response_model=list[OrganizationOut],
             summary="Организации в заданном радиусе от точки")
def organizations_in_radius(
    search: RadiusSearch,
    db: Session = Depends(get_db),
    api_key: str = Depends(get_api_key),
):
    all_orgs = db.query(Organization).options(
        joinedload(Organization.building),
        joinedload(Organization.phones),
        joinedload(Organization.activities),
    ).all()

    return [
        org for org in all_orgs
        if _haversine_km(
            search.latitude, search.longitude,
            org.building.latitude, org.building.longitude
        ) <= search.radius_km
    ]


@router.post("/in-rectangle", response_model=list[OrganizationOut],
             summary="Организации в прямоугольной области")
def organizations_in_rectangle(
    search: RectangleSearch,
    db: Session = Depends(get_db),
    api_key: str = Depends(get_api_key),
):
    orgs = db.query(Organization).join(Organization.building).filter(
        Building.latitude.between(search.lat_min, search.lat_max),
        Building.longitude.between(search.lon_min, search.lon_max),
    ).options(
        joinedload(Organization.building),
        joinedload(Organization.phones),
        joinedload(Organization.activities),
    ).all()
    return orgs


@router.get("/{org_id}", response_model=OrganizationOut,
            summary="Информация об организации по ID")
def get_organization(
    org_id: int,
    db: Session = Depends(get_db),
    api_key: str = Depends(get_api_key),
):
    org = db.query(Organization).options(
        joinedload(Organization.building),
        joinedload(Organization.phones),
        joinedload(Organization.activities),
    ).filter(Organization.id == org_id).first()

    if not org:
        raise HTTPException(status_code=404, detail="Организация не найдена")
    return org


@router.post("/", response_model=OrganizationOut, status_code=201,
             summary="Создать организацию")
def create_organization(
    data: OrganizationCreate,
    db: Session = Depends(get_db),
    api_key: str = Depends(get_api_key),
):
    building = db.get(Building, data.building_id)
    if not building:
        raise HTTPException(status_code=404, detail="Здание не найдено")

    org = Organization(name=data.name, building_id=data.building_id)

    for number in data.phone_numbers:
        org.phones.append(Phone(number=number))

    for act_id in data.activity_ids:
        activity = db.get(Activity, act_id)
        if not activity:
            raise HTTPException(status_code=404, detail=f"Деятельность id={act_id} не найдена")
        org.activities.append(activity)

    db.add(org)
    db.commit()
    db.refresh(org)
    return org
