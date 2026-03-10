# app/routers/activities.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.security import get_api_key
from app.models.models import Activity
from app.schemas.schemas import ActivityOut, ActivityCreate

router = APIRouter(prefix="/activities", tags=["activities"])

MAX_LEVEL = 3


@router.get("/", response_model=list[ActivityOut], summary="Дерево всех видов деятельности")
def list_activities(
    db: Session = Depends(get_db),
    api_key: str = Depends(get_api_key),
):
    return db.query(Activity).filter(Activity.parent_id == None).options(
        joinedload(Activity.children).joinedload(Activity.children)
    ).all()


@router.post("/", response_model=ActivityOut, status_code=201, summary="Создать вид деятельности")
def create_activity(
    data: ActivityCreate,
    db: Session = Depends(get_db),
    api_key: str = Depends(get_api_key),
):
    level = 1

    if data.parent_id is not None:
        parent = db.get(Activity, data.parent_id)
        if not parent:
            raise HTTPException(status_code=404, detail="Родительский вид деятельности не найден")
        level = parent.level + 1

        if level > MAX_LEVEL:
            raise HTTPException(
                status_code=400,
                detail=f"Превышен максимальный уровень вложенности ({MAX_LEVEL})"
            )

    activity = Activity(name=data.name, parent_id=data.parent_id, level=level)
    db.add(activity)
    db.commit()
    db.refresh(activity)
    return activity
