from datetime import date, datetime
from contextlib import contextmanager
from threading import Lock

from sqlalchemy import true

from app.extensions import db
from app.models import Booking, Resource


class BookingValidationError(ValueError):
    pass


_resource_locks = {}
_resource_locks_guard = Lock()


@contextmanager
def booking_resource_lock(resource_id):
    """Serialize competing booking requests in a single application process."""
    with _resource_locks_guard:
        lock = _resource_locks.setdefault(resource_id, Lock())
    with lock:
        yield


def parse_booking_request(resource_id, booking_date, start_time, end_time, purpose):
    try:
        parsed_date = date.fromisoformat(booking_date)
        parsed_start = datetime.strptime(start_time, "%H:%M").time()
        parsed_end = datetime.strptime(end_time, "%H:%M").time()
    except (TypeError, ValueError):
        raise BookingValidationError("Enter a valid date and time.")

    if parsed_date < date.today():
        raise BookingValidationError("Booking date cannot be in the past.")
    if parsed_start >= parsed_end:
        raise BookingValidationError("End time must be after start time.")
    if len(purpose.strip()) < 3:
        raise BookingValidationError("Purpose must be at least 3 characters.")

    if db.engine.dialect.name == "mssql":
        db.session.execute(
            db.text("SELECT id FROM resources WITH (UPDLOCK, SERIALIZABLE) WHERE id = :resource_id"),
            {"resource_id": resource_id},
        )

    resource = db.session.execute(
        db.select(Resource)
        .where(Resource.id == resource_id, Resource.is_available == true())
        .with_for_update()
    ).scalar_one_or_none()
    if resource is None:
        raise BookingValidationError("This resource is unavailable.")

    conflict = has_conflict(resource.id, parsed_date, parsed_start, parsed_end)
    if conflict:
        raise BookingValidationError("This time overlaps another pending or approved booking.")

    return resource, parsed_date, parsed_start, parsed_end, purpose.strip()


def has_conflict(resource_id, booking_date, start_time, end_time, exclude_booking_id=None):
    statement = db.select(Booking).where(
        Booking.resource_id == resource_id,
        Booking.booking_date == booking_date,
        Booking.status.in_(["Pending", "Approved"]),
        Booking.start_time < end_time,
        Booking.end_time > start_time,
    )
    if exclude_booking_id is not None:
        statement = statement.where(Booking.id != exclude_booking_id)

    return db.session.execute(statement).scalar_one_or_none() is not None
