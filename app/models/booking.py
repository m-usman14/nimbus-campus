from datetime import datetime, timezone

from app.extensions import db


class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    resource_id = db.Column(db.Integer, db.ForeignKey("resources.id", ondelete="CASCADE"), nullable=False, index=True)
    booking_date = db.Column(db.Date, nullable=False, index=True)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    purpose = db.Column(db.String(500), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="Pending", index=True)
    admin_comment = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User", back_populates="bookings")
    resource = db.relationship("Resource", back_populates="bookings")

    __table_args__ = (
        db.CheckConstraint("status IN ('Pending', 'Approved', 'Rejected', 'Cancelled')", name="ck_bookings_status"),
        db.CheckConstraint("start_time < end_time", name="ck_bookings_time_range"),
        db.Index("ix_bookings_resource_date_status", "resource_id", "booking_date", "status"),
    )
