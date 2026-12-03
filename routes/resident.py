from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import (
    db,
    Complaint,
    Visitor,
    MaintenanceRecord,
    Announcement,
    FacilityBooking,
)
from routes.helpers import role_required, get_current_user, parse_date_safe

resident_bp = Blueprint("resident", __name__, url_prefix="/resident")

AVAILABLE_FACILITIES = [
    "Clubhouse",
    "Community Hall",
    "Badminton Court",
    "Swimming Pool Deck",
    "Rooftop Lounge",
]

TIME_SLOTS = [
    "07:00 AM - 09:00 AM",
    "10:00 AM - 12:00 PM",
    "02:00 PM - 04:00 PM",
    "04:00 PM - 06:00 PM",
    "06:00 PM - 08:00 PM",
]


@resident_bp.route("/dashboard")
@role_required("resident")
def dashboard():
    user = get_current_user()
    profile = user.resident_profile

    open_complaints_count = user.complaints.filter(
        Complaint.status.in_(["Open", "In Progress"])
    ).count()
    pending_visitors_count = user.visitors.filter_by(status="Pending").count()
    pending_maintenance_count = user.maintenance_records.filter_by(status="Pending").count()
    approved_bookings_count = user.facility_bookings.filter_by(status="Approved").count()

    recent_announcements = Announcement.query.order_by(Announcement.created_at.desc()).limit(3).all()
    recent_complaints = user.complaints.order_by(Complaint.created_at.desc()).limit(4).all()
    recent_visitors = user.visitors.order_by(Visitor.visit_date.desc()).limit(4).all()

    return render_template(
        "resident/dashboard.html",
        user=user,
        profile=profile,
        open_complaints_count=open_complaints_count,
        pending_visitors_count=pending_visitors_count,
        pending_maintenance_count=pending_maintenance_count,
        approved_bookings_count=approved_bookings_count,
        recent_announcements=recent_announcements,
        recent_complaints=recent_complaints,
        recent_visitors=recent_visitors,
    )


# ---------------- RESIDENT COMPLAINTS ----------------
@resident_bp.route("/complaints", methods=["GET", "POST"])
@role_required("resident")
def complaints():
    user = get_current_user()

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "Plumbing").strip()
        priority = request.form.get("priority", "Medium").strip()
        description = request.form.get("description", "").strip()

        if not title or not description:
            flash("Please provide both a complaint title and description.", "danger")
            return redirect(url_for("resident.complaints"))

        complaint = Complaint(
            resident_id=user.id,
            title=title,
            category=category or "Other",
            priority=priority if priority in ("Low", "Medium", "High") else "Medium",
            description=description,
            status="Open",
        )
        db.session.add(complaint)
        db.session.commit()
        flash("Your complaint has been submitted and assigned status 'Open'.", "success")
        return redirect(url_for("resident.complaints"))

    status_filter = request.args.get("status", "").strip()
    query = user.complaints
    if status_filter:
        query = query.filter_by(status=status_filter)

    items = query.order_by(Complaint.created_at.desc()).all()
    return render_template(
        "resident/complaints.html",
        complaints=items,
        status_filter=status_filter,
    )


# ---------------- RESIDENT VISITORS ----------------
@resident_bp.route("/visitors", methods=["GET", "POST"])
@role_required("resident")
def visitors():
    user = get_current_user()

    if request.method == "POST":
        visitor_name = request.form.get("visitor_name", "").strip()
        visitor_phone = request.form.get("visitor_phone", "").strip()
        visit_date_raw = request.form.get("visit_date", "").strip()
        purpose = request.form.get("purpose", "").strip()

        if not all([visitor_name, visit_date_raw, purpose]):
            flash("Visitor name, visit date, and purpose are required.", "danger")
            return redirect(url_for("resident.visitors"))

        visit_date = parse_date_safe(visit_date_raw)
        if not visit_date:
            flash("Please provide a valid visit date.", "danger")
            return redirect(url_for("resident.visitors"))

        visitor = Visitor(
            resident_id=user.id,
            visitor_name=visitor_name,
            visitor_phone=visitor_phone or None,
            visit_date=visit_date,
            purpose=purpose,
            status="Pending",
        )
        db.session.add(visitor)
        db.session.commit()
        flash(f"Visitor '{visitor_name}' registered and awaiting administrator approval.", "success")
        return redirect(url_for("resident.visitors"))

    status_filter = request.args.get("status", "").strip()
    query = user.visitors
    if status_filter:
        query = query.filter_by(status=status_filter)

    items = query.order_by(Visitor.visit_date.desc(), Visitor.created_at.desc()).all()
    return render_template(
        "resident/visitors.html",
        visitors=items,
        status_filter=status_filter,
        today_iso=date.today().isoformat(),
    )


# ---------------- RESIDENT MAINTENANCE ----------------
@resident_bp.route("/maintenance")
@role_required("resident")
def maintenance():
    user = get_current_user()
    status_filter = request.args.get("status", "").strip()

    query = user.maintenance_records
    if status_filter:
        query = query.filter_by(status=status_filter)

    records = query.order_by(MaintenanceRecord.due_date.desc()).all()
    total_pending = sum(r.amount for r in user.maintenance_records.filter_by(status="Pending").all())
    total_paid = sum(r.amount for r in user.maintenance_records.filter_by(status="Paid").all())

    return render_template(
        "resident/maintenance.html",
        records=records,
        status_filter=status_filter,
        total_pending=total_pending,
        total_paid=total_paid,
    )


# ---------------- RESIDENT ANNOUNCEMENTS ----------------
@resident_bp.route("/announcements")
@role_required("resident")
def announcements():
    category_filter = request.args.get("category", "").strip()
    query = Announcement.query
    if category_filter:
        query = query.filter_by(category=category_filter)

    items = query.order_by(Announcement.created_at.desc()).all()
    return render_template(
        "resident/announcements.html",
        announcements=items,
        category_filter=category_filter,
    )


# ---------------- RESIDENT FACILITY BOOKINGS ----------------
@resident_bp.route("/bookings", methods=["GET", "POST"])
@role_required("resident")
def bookings():
    user = get_current_user()

    if request.method == "POST":
        facility_name = request.form.get("facility_name", "").strip()
        booking_date_raw = request.form.get("booking_date", "").strip()
        time_slot = request.form.get("time_slot", "").strip()
        purpose = request.form.get("purpose", "").strip()

        if not all([facility_name, booking_date_raw, time_slot, purpose]):
            flash("Please select a facility, date, time slot, and enter a purpose.", "danger")
            return redirect(url_for("resident.bookings"))

        booking_date = parse_date_safe(booking_date_raw)
        if not booking_date:
            flash("Please provide a valid booking date.", "danger")
            return redirect(url_for("resident.bookings"))

        if booking_date < date.today():
            flash("Booking date cannot be in the past.", "danger")
            return redirect(url_for("resident.bookings"))

        conflict = FacilityBooking.query.filter_by(
            facility_name=facility_name,
            booking_date=booking_date,
            time_slot=time_slot,
            status="Approved",
        ).first()
        if conflict:
            flash(
                f"{facility_name} is already booked on {booking_date.strftime('%d %b %Y')} for {time_slot}.",
                "warning",
            )
            return redirect(url_for("resident.bookings"))

        booking = FacilityBooking(
            resident_id=user.id,
            facility_name=facility_name,
            booking_date=booking_date,
            time_slot=time_slot,
            purpose=purpose,
            status="Pending",
        )
        db.session.add(booking)
        db.session.commit()
        flash(f"Facility booking request for {facility_name} submitted.", "success")
        return redirect(url_for("resident.bookings"))

    status_filter = request.args.get("status", "").strip()
    query = user.facility_bookings
    if status_filter:
        query = query.filter_by(status=status_filter)

    items = query.order_by(FacilityBooking.booking_date.desc(), FacilityBooking.created_at.desc()).all()
    return render_template(
        "resident/bookings.html",
        bookings=items,
        facilities=AVAILABLE_FACILITIES,
        time_slots=TIME_SLOTS,
        status_filter=status_filter,
        today_iso=date.today().isoformat(),
    )
