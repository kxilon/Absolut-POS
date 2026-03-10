from sqlalchemy import Column, Integer, String, Float, ForeignKey, Table
from sqlalchemy.orm import relationship
from app.core.database import Base


organization_activity = Table(
    "organization_activity",  # имя таблицы в БД
    Base.metadata,
    Column("organization_id", Integer, ForeignKey("organizations.id"), primary_key=True),
    Column("activity_id", Integer, ForeignKey("activities.id"), primary_key=True),
)


class Building(Base):
    __tablename__ = "buildings"  # имя таблицы в базе данных

    id = Column(Integer, primary_key=True, index=True)


    address = Column(String, nullable=False)


    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)

    organizations = relationship("Organization", back_populates="building")



class Activity(Base):
    __tablename__ = "activities"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    parent_id = Column(Integer, ForeignKey("activities.id"), nullable=True)
    level = Column(Integer, nullable=False, default=1)


    children = relationship("Activity", back_populates="parent")

    parent = relationship("Activity", back_populates="children", remote_side=[id])

    organizations = relationship(
        "Organization",
        secondary=organization_activity,
        back_populates="activities"
    )



class Organization(Base):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    building_id = Column(Integer, ForeignKey("buildings.id"), nullable=False)

    building = relationship("Building", back_populates="organizations")

    phones = relationship("Phone", back_populates="organization", cascade="all, delete-orphan")

    activities = relationship("Activity", secondary=organization_activity,
        back_populates="organizations"
    )


class Phone(Base):
    __tablename__ = "phones"

    id = Column(Integer, primary_key=True, index=True)
    number = Column(String, nullable=False)

    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)

    organization = relationship("Organization", back_populates="phones")
