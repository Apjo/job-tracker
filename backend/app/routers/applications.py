from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..database import get_db

router = APIRouter(prefix="/applications", tags=["applications"])


@router.get("/", response_model=list[schemas.ApplicationOut])
def list_applications(
    status: str | None = None,
    sort_by: str = "applied_date",
    direction: str = "desc",
    include_archived: bool = False,
    db: Session = Depends(get_db),
):
    return crud.get_applications(
        db,
        status=status,
        sort_by=sort_by,
        direction=direction,
        include_archived=include_archived,
    )


@router.post("/", response_model=schemas.ApplicationOut)
def create_application(
    application: schemas.ApplicationCreate, db: Session = Depends(get_db)
):
    return crud.create_application(db, application)


@router.get("/{application_id}", response_model=schemas.ApplicationOut)
def get_application(application_id: int, db: Session = Depends(get_db)):
    obj = crud.get_application(db, application_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Application not found")
    return obj


@router.patch("/{application_id}", response_model=schemas.ApplicationOut)
def update_application(
    application_id: int,
    update: schemas.ApplicationUpdate,
    db: Session = Depends(get_db),
):
    obj = crud.update_application(db, application_id, update)
    if not obj:
        raise HTTPException(status_code=404, detail="Application not found")
    return obj


@router.delete("/{application_id}")
def delete_application(application_id: int, db: Session = Depends(get_db)):
    ok = crud.delete_application(db, application_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Application not found")
    return {"ok": True}
