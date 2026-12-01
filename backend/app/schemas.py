from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict

from .models import ApplicationStatus


class CompanyBase(BaseModel):
    name: str
    website: Optional[str] = None


class CompanyCreate(CompanyBase):
    pass


class CompanyOut(CompanyBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ApplicationBase(BaseModel):
    role: str
    status: ApplicationStatus = ApplicationStatus.APPLIED
    applied_date: date
    notes: Optional[str] = None


class ApplicationCreate(ApplicationBase):
    company_id: int


class ApplicationUpdate(BaseModel):
    role: Optional[str] = None
    status: Optional[ApplicationStatus] = None
    notes: Optional[str] = None


class ApplicationOut(ApplicationBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    company_id: int
    last_update_date: date
    company: CompanyOut


class StatsOut(BaseModel):
    total: int
    by_status: dict
    most_recent_activity: Optional[ApplicationOut] = None
