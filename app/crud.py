from datetime import date, timedelta
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models, schemas


def get_contact(db: Session, contact_id: int) -> Optional[models.Contact]:
    return db.get(models.Contact, contact_id)


def get_contact_by_email(db: Session, email: str) -> Optional[models.Contact]:
    return db.scalar(select(models.Contact).where(models.Contact.email == email))


def get_contacts(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    first_name: Optional[str] = None,
    last_name: Optional[str] = None,
    email: Optional[str] = None,
) -> list[models.Contact]:
    stmt = select(models.Contact)
    if first_name:
        stmt = stmt.where(models.Contact.first_name.ilike(f"%{first_name}%"))
    if last_name:
        stmt = stmt.where(models.Contact.last_name.ilike(f"%{last_name}%"))
    if email:
        stmt = stmt.where(models.Contact.email.ilike(f"%{email}%"))
    stmt = stmt.order_by(models.Contact.id).offset(skip).limit(limit)
    return list(db.scalars(stmt).all())


def create_contact(db: Session, contact: schemas.ContactCreate) -> models.Contact:
    db_contact = models.Contact(**contact.model_dump())
    db.add(db_contact)
    db.commit()
    db.refresh(db_contact)
    return db_contact


def update_contact(
    db: Session, contact_id: int, contact: schemas.ContactUpdate
) -> Optional[models.Contact]:
    db_contact = get_contact(db, contact_id)
    if db_contact is None:
        return None
    for key, value in contact.model_dump().items():
        setattr(db_contact, key, value)
    db.commit()
    db.refresh(db_contact)
    return db_contact


def delete_contact(db: Session, contact_id: int) -> Optional[models.Contact]:
    db_contact = get_contact(db, contact_id)
    if db_contact is None:
        return None
    db.delete(db_contact)
    db.commit()
    return db_contact


def get_upcoming_birthdays(db: Session, days: int = 7) -> list[models.Contact]:
    today = date.today()
    end = today + timedelta(days=days)
    contacts = list(db.scalars(select(models.Contact)).all())

    upcoming: list[models.Contact] = []
    for contact in contacts:
        try:
            bday_this_year = contact.birthday.replace(year=today.year)
        except ValueError:
            # 29 February in a non-leap year — move to the 28th
            bday_this_year = contact.birthday.replace(year=today.year, day=28)

        candidate = bday_this_year if bday_this_year >= today else bday_this_year.replace(
            year=today.year + 1
        )
        if today <= candidate <= end:
            upcoming.append(contact)

    upcoming.sort(key=lambda c: (c.birthday.month, c.birthday.day))
    return upcoming
