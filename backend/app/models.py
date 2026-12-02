import enum
from datetime import date

from sqlalchemy import Boolean, Column, Integer, String, Date, ForeignKey, Enum, Text
from sqlalchemy.orm import relationship

from .database import Base


class ApplicationStatus(str, enum.Enum):
    APPLIED = "APPLIED"
    PHONE_SCREEN = "PHONE_SCREEN"
    ONSITE = "ONSITE"
    OFFER = "OFFER"
    REJECTED = "REJECTED"
    GHOSTED = "GHOSTED"


class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True)
    website = Column(String, nullable=True)

    applications = relationship(
        "Application", back_populates="company", cascade="all, delete-orphan"
    )


class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    role = Column(String, nullable=False)
    status = Column(Enum(ApplicationStatus), default=ApplicationStatus.APPLIED)
    applied_date = Column(Date, default=date.today)
    last_update_date = Column(Date, default=date.today)
    notes = Column(Text, nullable=True)
    archived = Column(Boolean, nullable=False, default=False, server_default="0")

    company = relationship("Company", back_populates="applications")
    activities = relationship("Activity", back_populates="application", cascade="all, delete-orphan")


class Activity(Base):
    __tablename__ = "activities"

    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=False)
    activity_type = Column(String, nullable=False)
    activity_date = Column(Date, nullable=False, default=date.today)

    application = relationship("Application", back_populates="activities")
