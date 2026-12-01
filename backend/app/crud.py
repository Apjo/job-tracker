from sqlalchemy.orm import Session

from . import models, schemas
from .utils.sorting import get_order_clause


def get_companies(db: Session):
    return db.query(models.Company).order_by(models.Company.name.asc()).all()


def create_company(db: Session, company: schemas.CompanyCreate):
    obj = models.Company(**company.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def get_applications(
    db: Session,
    status: str | None = None,
    sort_by: str = "applied_date",
    direction: str = "desc",
):
    query = db.query(models.Application)
    if status:
        query = query.filter(models.Application.status == status)
    query = query.order_by(get_order_clause(models.Application, sort_by, direction))
    return query.all()


def get_application(db: Session, application_id: int):
    return (
        db.query(models.Application)
        .filter(models.Application.id == application_id)
        .first()
    )


def create_application(db: Session, application: schemas.ApplicationCreate):
    obj = models.Application(**application.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def update_application(
    db: Session, application_id: int, update: schemas.ApplicationUpdate
):
    import datetime

    obj = get_application(db, application_id)
    if not obj:
        return None
    data = update.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(obj, key, value)
    obj.last_update_date = datetime.date.today()
    db.commit()
    db.refresh(obj)
    return obj


def delete_application(db: Session, application_id: int):
    obj = get_application(db, application_id)
    if not obj:
        return False
    db.delete(obj)
    db.commit()
    return True


def get_stats(db: Session):
    apps = db.query(models.Application).all()
    by_status = {}
    for a in apps:
        by_status[a.status.value] = by_status.get(a.status.value, 0) + 1

    most_recent = get_applications(
        db, sort_by="last_update_date", direction="desc"
    )
    most_recent_activity = most_recent[0] if most_recent else None

    return {
        "total": len(apps),
        "by_status": by_status,
        "most_recent_activity": most_recent_activity,
    }
