from datetime import datetime, date
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(db.Model):
    """Application user supporting Administrator and Resident roles."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="resident")  # 'admin' or 'resident'
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(30), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    resident_profile = db.relationship(
        "ResidentProfile",
        backref="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    complaints = db.relationship(
        "Complaint",
        backref="resident",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )
    visitors = db.relationship(
        "Visitor",
        backref="resident",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )
    maintenance_records = db.relationship(
        "MaintenanceRecord",
        backref="resident",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )
    facility_bookings = db.relationship(
        "FacilityBooking",
        backref="resident",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"


class ResidentProfile(db.Model):
    """Apartment and occupancy details for a resident user."""

    __tablename__ = "resident_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    block = db.Column(db.String(40), nullable=False)
    unit_number = db.Column(db.String(30), nullable=False, unique=True)
    floor = db.Column(db.Integer, nullable=False, default=1)
    occupancy_type = db.Column(db.String(20), nullable=False, default="Owner")  # Owner / Tenant
    family_members = db.Column(db.Integer, nullable=False, default=1)
    move_in_date = db.Column(db.Date, nullable=False, default=date.today)
    status = db.Column(db.String(20), nullable=False, default="Active")  # Active / Inactive
    emergency_contact = db.Column(db.String(100), nullable=True)


class Complaint(db.Model):
    """Resident complaint / maintenance issue ticket."""

    __tablename__ = "complaints"

    id = db.Column(db.Integer, primary_key=True)
    resident_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title = db.Column(db.String(160), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    priority = db.Column(db.String(20), nullable=False, default="Medium")
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="Open")  # Open / In Progress / Resolved
    admin_response = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )


class Visitor(db.Model):
    """Pre-registered visitor entry request submitted by a resident."""

    __tablename__ = "visitors"

    id = db.Column(db.Integer, primary_key=True)
    resident_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    visitor_name = db.Column(db.String(120), nullable=False)
    visitor_phone = db.Column(db.String(30), nullable=True)
    visit_date = db.Column(db.Date, nullable=False)
    purpose = db.Column(db.String(160), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="Pending")  # Pending / Approved / Rejected
    admin_note = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


class MaintenanceRecord(db.Model):
    """Monthly apartment maintenance fee record."""

    __tablename__ = "maintenance_records"

    id = db.Column(db.Integer, primary_key=True)
    resident_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    billing_month = db.Column(db.String(20), nullable=False)  # e.g. 'December 2026'
    amount = db.Column(db.Float, nullable=False)
    due_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="Pending")  # Paid / Pending
    paid_at = db.Column(db.DateTime, nullable=True)
    notes = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


class Announcement(db.Model):
    """Community-wide notice published by an administrator."""

    __tablename__ = "announcements"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False)
    category = db.Column(db.String(40), nullable=False, default="General")
    priority = db.Column(db.String(20), nullable=False, default="Normal")  # Normal / Important
    content = db.Column(db.Text, nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    author = db.relationship("User", foreign_keys=[created_by])


class FacilityBooking(db.Model):
    """Shared amenity / facility reservation request."""

    __tablename__ = "facility_bookings"

    id = db.Column(db.Integer, primary_key=True)
    resident_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    facility_name = db.Column(db.String(80), nullable=False)
    booking_date = db.Column(db.Date, nullable=False)
    time_slot = db.Column(db.String(50), nullable=False)
    purpose = db.Column(db.String(160), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="Pending")  # Pending / Approved / Rejected
    admin_note = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
