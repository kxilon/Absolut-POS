from pydantic import BaseModel, Field
from typing import Optional


class PhoneBase(BaseModel):
    number: str


class PhoneOut(PhoneBase):
    id: int
    model_config = {"from_attributes": True}


class BuildingBase(BaseModel):
    address: str
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)


class BuildingCreate(BuildingBase):
    pass


class BuildingOut(BuildingBase):
    id: int
    model_config = {"from_attributes": True}


class ActivityBase(BaseModel):
    name: str
    parent_id: Optional[int] = None

class ActivityCreate(ActivityBase):
    pass


class ActivityOut(BaseModel):
    id: int
    name: str
    level: int
    parent_id: Optional[int] = None
    children: list["ActivityOut"] = []

    model_config = {"from_attributes": True}


ActivityOut.model_rebuild()


class OrganizationBase(BaseModel):
    name: str
    building_id: int


class OrganizationCreate(OrganizationBase):

    phone_numbers: list[str] = []
    activity_ids: list[int] = []

class OrganizationOut(BaseModel):
    id: int
    name: str
    building: BuildingOut
    phones: list[PhoneOut] = []
    activities: list[ActivityOut] = []

    model_config = {"from_attributes": True}


class RadiusSearch(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    radius_km: float = Field(..., gt=0)


class RectangleSearch(BaseModel):
    lat_min: float = Field(..., ge=-90, le=90)
    lat_max: float = Field(..., ge=-90, le=90)
    lon_min: float = Field(..., ge=-180, le=180)
    lon_max: float = Field(..., ge=-180, le=180)
