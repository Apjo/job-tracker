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
    include_archived: bool = False,
):
    query = db.query(models.Application)
    if not include_archived:
        query = query.filter(models.Application.archived.is_(False))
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


def record_activity(db: Session, application_id: int, activity_type: str):
    import datetime

    db.add(
        models.Activity(
            application_id=application_id,
            activity_type=activity_type,
            activity_date=datetime.date.today(),
        )
    )


def create_application(db: Session, application: schemas.ApplicationCreate):
    obj = models.Application(**application.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    record_activity(db, obj.id, "CREATED")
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

    if "archived" in data:
        activity_type = "ARCHIVED" if obj.archived else "UNARCHIVED"
    else:
        activity_type = "UPDATED"
    record_activity(db, obj.id, activity_type)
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
    import datetime

    apps = db.query(models.Application).all()
    by_status = {}
    for a in apps:
        by_status[a.status.value] = by_status.get(a.status.value, 0) + 1

    cutoff = datetime.date.today() - datetime.timedelta(days=30)
    recent_activities = (
        db.query(models.Activity)
        .filter(models.Activity.activity_date >= cutoff)
        .order_by(models.Activity.activity_date.desc(), models.Activity.id.desc())
        .all()
    )

    if recent_activities:
        latest_activity = recent_activities[0]
        most_recent_activity = get_application(db, latest_activity.application_id)
        activity_type = latest_activity.activity_type
        activity_date = latest_activity.activity_date
    else:
        most_recent = get_applications(
            db,
            sort_by="last_update_date",
            direction="desc",
            include_archived=True,
        )
        most_recent_activity = most_recent[0] if most_recent else None
        activity_type = "UPDATED" if most_recent_activity else None
        activity_date = (
            most_recent_activity.last_update_date if most_recent_activity else None
        )

    return {
        "total": len(apps),
        "by_status": by_status,
        "most_recent_activity": most_recent_activity,
        "activity_type": activity_type,
        "activity_date": activity_date,
        "recent_activity": recent_activities,
    }
