from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..database import get_db

router = APIRouter(prefix="/contacts", tags=["contacts"])


@router.get("/", response_model=list[schemas.ContactResponse])
def list_contacts(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    first_name: Optional[str] = Query(None, description="Search by first name (partial match)"),
    last_name: Optional[str] = Query(None, description="Search by last name (partial match)"),
    email: Optional[str] = Query(None, description="Search by email (partial match)"),
    db: Session = Depends(get_db),
):
    return crud.get_contacts(
        db, skip=skip, limit=limit, first_name=first_name, last_name=last_name, email=email
    )


@router.get("/birthdays", response_model=list[schemas.ContactResponse])
def upcoming_birthdays(
    days: int = Query(7, ge=1, le=365, description="Window in days (default: 7)"),
    db: Session = Depends(get_db),
):
    return crud.get_upcoming_birthdays(db, days=days)


@router.post(
    "/",
    response_model=schemas.ContactResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_contact(contact: schemas.ContactCreate, db: Session = Depends(get_db)):
    if crud.get_contact_by_email(db, contact.email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Contact with this email already exists",
        )
    try:
        return crud.create_contact(db, contact)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Contact with this email already exists",
        )


@router.get("/{contact_id}", response_model=schemas.ContactResponse)
def get_contact(contact_id: int, db: Session = Depends(get_db)):
    contact = crud.get_contact(db, contact_id)
    if contact is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contact not found")
    return contact


@router.put("/{contact_id}", response_model=schemas.ContactResponse)
def update_contact(
    contact_id: int, contact: schemas.ContactUpdate, db: Session = Depends(get_db)
):
    try:
        updated = crud.update_contact(db, contact_id, contact)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Contact with this email already exists",
        )
    if updated is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contact not found")
    return updated


@router.delete("/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contact(contact_id: int, db: Session = Depends(get_db)):
    deleted = crud.delete_contact(db, contact_id)
    if deleted is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contact not found")
    return None
