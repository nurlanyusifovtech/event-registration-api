from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Event, Registration
from app.schemas import (
    EventCreate,
    EventResponse,
    EventDetailResponse,
    RegistrationCreate,
    RegistrationResponse,
)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Event Registration API",
    description="Tədbirlərə qeydiyyat üçün sadə REST API",
    version="1.0.0",
)


@app.post(
    "/events",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_event(payload: EventCreate, db: Session = Depends(get_db)):
    event_obj = Event(
        name=payload.name,
        date=payload.date,
        capacity=payload.capacity,
    )
    db.add(event_obj)
    db.commit()
    db.refresh(event_obj)
    return event_obj


@app.post(
    "/events/{event_id}/registrations",
    response_model=RegistrationResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_for_event(
    event_id: int,
    payload: RegistrationCreate,
    db: Session = Depends(get_db),
):
    # SQLite-da yazı tranzaksiyasını dərhal kilidləyərək paralel yazmalarda race condition riskini azaldırıq
    if db.bind and db.bind.dialect.name == "sqlite":
        db.connection().exec_driver_sql("BEGIN IMMEDIATE")

    try:
        event_obj = db.query(Event).filter(Event.id == event_id).first()
        if not event_obj:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Göstərilən ID-yə uyğun tədbir tapılmadı.",
            )

        existing_reg = (
            db.query(Registration)
            .filter(
                Registration.event_id == event_id,
                Registration.email == payload.email,
            )
            .first()
        )
        if existing_reg:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Bu e-poçt ünvanı ilə tədbirə artıq qeydiyyatdan keçilib.",
            )

        registered_count = (
            db.query(func.count(Registration.id))
            .filter(Registration.event_id == event_id)
            .scalar()
        )

        if registered_count >= event_obj.capacity:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Tədbirdə boş yer qalmayıb.",
            )

        registration = Registration(
            event_id=event_id,
            name=payload.name,
            email=payload.email,
        )
        db.add(registration)
        db.commit()
        db.refresh(registration)
        return registration

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Bu e-poçt ünvanı ilə tədbirə artıq qeydiyyatdan keçilib.",
        )
    except HTTPException:
        raise
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Qeydiyyat zamanı daxili xəta baş verdi.",
        )


@app.get(
    "/events/{event_id}",
    response_model=EventDetailResponse,
    status_code=status.HTTP_200_OK,
)
def get_event_details(event_id: int, db: Session = Depends(get_db)):
    event_obj = db.query(Event).filter(Event.id == event_id).first()
    if not event_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Göstərilən ID-yə uyğun tədbir tapılmadı.",
        )

    registered_count = (
        db.query(func.count(Registration.id))
        .filter(Registration.event_id == event_id)
        .scalar()
    )
    available_spots = max(event_obj.capacity - registered_count, 0)

    return EventDetailResponse(
        id=event_obj.id,
        name=event_obj.name,
        date=event_obj.date,
        capacity=event_obj.capacity,
        registered_count=registered_count,
        available_spots=available_spots,
    )