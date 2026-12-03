from datetime import datetime, date
from flask import Blueprint, render_template, request, redirect, url_for, flash
from sqlalchemy import func
from models import (
    db,
    User,
    ResidentProfile,
    Complaint,
    Visitor,
    MaintenanceRecord,
    Announcement,
    FacilityBooking,
)
from routes.helpers import role_required, get_current_user, parse_date_safe

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/dashboard")
@role_required("admin")
def dashboard():
    total_residents = User.query.filter_by(role="resident").count()
    open_complaints = Complaint.query.filter(Complaint.status.in_(["Open", "In Progress"])).count()
    pending_visitors = Visitor.query.filter_by(status="Pending").count()
    pending_bookings = FacilityBooking.query.filter_by(status="Pending").count()

    paid_maintenance_count = MaintenanceRecord.query.filter_by(status="Paid").count()
    pending_maintenance_count = MaintenanceRecord.query.filter_by(status="Pending").count()
    paid_amount = (
        db.session.query(func.coalesce(func.sum(MaintenanceRecord.amount), 0.0))
        .filter(MaintenanceRecord.status == "Paid")
        .scalar()
    )
    pending_amount = (
        db.session.query(func.coalesce(func.sum(MaintenanceRecord.amount), 0.0))
        .filter(MaintenanceRecord.status == "Pending")
        .scalar()
    )

    # Chart.js data: Complaint counts by status
    complaint_status_counts = {
        "Open": Complaint.query.filter_by(status="Open").count(),
        "In Progress": Complaint.query.filter_by(status="In Progress").count(),
        "Resolved": Complaint.query.filter_by(status="Resolved").count(),
    }

    # Chart.js data: Complaints by category
    category_rows = (
        db.session.query(Complaint.category, func.count(Complaint.id))
        .group_by(Complaint.category)
        .all()
    )
    complaint_categories = {row[0]: row[1] for row in category_rows}

    recent_complaints = Complaint.query.order_by(Complaint.created_at.desc()).limit(5).all()
    recent_visitors = Visitor.query.order_by(Visitor.created_at.desc()).limit(5).all()
    recent_announcements = Announcement.query.order_by(Announcement.created_at.desc()).limit(3).all()

    return render_template(
        "admin/dashboard.html",
        total_residents=total_residents,
        open_complaints=open_complaints,
        pending_visitors=pending_visitors,
        pending_bookings=pending_bookings,
        paid_maintenance_count=paid_maintenance_count,
        pending_maintenance_count=pending_maintenance_count,
        paid_amount=paid_amount,
        pending_amount=pending_amount,
        complaint_status_counts=complaint_status_counts,
        complaint_categories=complaint_categories,
        recent_complaints=recent_complaints,
        recent_visitors=recent_visitors,
        recent_announcements=recent_announcements,
    )


# ---------------- RESIDENT MANAGEMENT ----------------
@admin_bp.route("/residents")
@role_required("admin")
def residents():
    search = request.args.get("search", "").strip()
    block_filter = request.args.get("block", "").strip()
    status_filter = request.args.get("status", "").strip()

    query = User.query.join(ResidentProfile).filter(User.role == "resident")
    if search:
        like_term = f"%{search}%"
        query = query.filter(
            db.or_(
                User.full_name.ilike(like_term),
                User.email.ilike(like_term),
                User.username.ilike(like_term),
                ResidentProfile.unit_number.ilike(like_term),
            )
        )
    if block_filter:
        query = query.filter(ResidentProfile.block == block_filter)
    if status_filter:
        query = query.filter(ResidentProfile.status == status_filter)

    resident_list = query.order_by(ResidentProfile.unit_number.asc()).all()
    blocks = [r[0] for r in db.session.query(ResidentProfile.block).distinct().order_by(ResidentProfile.block).all()]

    return render_template(
        "admin/residents.html",
        residents=resident_list,
        blocks=blocks,
        search=search,
        block_filter=block_filter,
        status_filter=status_filter,
    )


@admin_bp.route("/residents/add", methods=["POST"])
@role_required("admin")
def add_resident():
    full_name = request.form.get("full_name", "").strip()
    username = request.form.get("username", "").strip().lower()
    email = request.form.get("email", "").strip()
    phone = request.form.get("phone", "").strip()
    block = request.form.get("block", "").strip()
    unit_number = request.form.get("unit_number", "").strip().upper()
    floor_raw = request.form.get("floor", "1").strip()
    occupancy_type = request.form.get("occupancy_type", "Owner").strip()
    family_raw = request.form.get("family_members", "1").strip()
    move_in_raw = request.form.get("move_in_date", "").strip()
    emergency_contact = request.form.get("emergency_contact", "").strip()

    if not all([full_name, username, email, phone, block, unit_number]):
        flash("Please complete all required resident and unit fields.", "danger")
        return redirect(url_for("admin.residents"))

    if User.query.filter_by(username=username).first():
        flash(f"Username '{username}' is already taken.", "danger")
        return redirect(url_for("admin.residents"))

    if ResidentProfile.query.filter_by(unit_number=unit_number).first():
        flash(f"Unit '{unit_number}' is already assigned to another resident.", "danger")
        return redirect(url_for("admin.residents"))

    try:
        floor = max(0, int(floor_raw))
        family_members = max(1, int(family_raw))
    except ValueError:
        flash("Floor and family members must be valid numbers.", "danger")
        return redirect(url_for("admin.residents"))

    move_in_date = parse_date_safe(move_in_raw, date.today())

    user = User(
        username=username,
        role="resident",
        full_name=full_name,
        email=email,
        phone=phone,
    )
    user.set_password("resident123")
    db.session.add(user)
    db.session.flush()

    profile = ResidentProfile(
        user_id=user.id,
        block=block,
        unit_number=unit_number,
        floor=floor,
        occupancy_type=occupancy_type if occupancy_type in ("Owner", "Tenant") else "Owner",
        family_members=family_members,
        move_in_date=move_in_date,
        status="Active",
        emergency_contact=emergency_contact,
    )
    db.session.add(profile)
    db.session.commit()

    flash(f"Added demo resident {full_name} (Unit {unit_number}, default password: resident123).", "success")
    return redirect(url_for("admin.residents"))


@admin_bp.route("/residents/<int:user_id>/edit", methods=["POST"])
@role_required("admin")
def edit_resident(user_id):
    user = User.query.filter_by(id=user_id, role="resident").first_or_404()
    profile = user.resident_profile

    full_name = request.form.get("full_name", "").strip()
    email = request.form.get("email", "").strip()
    phone = request.form.get("phone", "").strip()
    block = request.form.get("block", "").strip()
    unit_number = request.form.get("unit_number", "").strip().upper()
    floor_raw = request.form.get("floor", "1").strip()
    occupancy_type = request.form.get("occupancy_type", "Owner").strip()
    family_raw = request.form.get("family_members", "1").strip()
    status = request.form.get("status", "Active").strip()
    emergency_contact = request.form.get("emergency_contact", "").strip()

    if not all([full_name, email, phone, block, unit_number]):
        flash("All required fields must be filled in.", "danger")
        return redirect(url_for("admin.residents"))

    existing_unit = ResidentProfile.query.filter(
        ResidentProfile.unit_number == unit_number,
        ResidentProfile.user_id != user.id,
    ).first()
    if existing_unit:
        flash(f"Unit '{unit_number}' is already assigned to another resident.", "danger")
        return redirect(url_for("admin.residents"))

    try:
        floor = max(0, int(floor_raw))
        family_members = max(1, int(family_raw))
    except ValueError:
        flash("Floor and family members must be valid numbers.", "danger")
        return redirect(url_for("admin.residents"))

    user.full_name = full_name
    user.email = email
    user.phone = phone

    profile.block = block
    profile.unit_number = unit_number
    profile.floor = floor
    profile.occupancy_type = occupancy_type if occupancy_type in ("Owner", "Tenant") else "Owner"
    profile.family_members = family_members
    profile.status = status if status in ("Active", "Inactive") else "Active"
    profile.emergency_contact = emergency_contact

    db.session.commit()
    flash(f"Updated resident record for {full_name}.", "success")
    return redirect(url_for("admin.residents"))


@admin_bp.route("/residents/<int:user_id>/delete", methods=["POST"])
@role_required("admin")
def delete_resident(user_id):
    user = User.query.filter_by(id=user_id, role="resident").first_or_404()
    name = user.full_name
    db.session.delete(user)
    db.session.commit()
    flash(f"Removed resident record for {name}.", "info")
    return redirect(url_for("admin.residents"))


# ---------------- COMPLAINT MANAGEMENT ----------------
@admin_bp.route("/complaints")
@role_required("admin")
def complaints():
    status_filter = request.args.get("status", "").strip()
    category_filter = request.args.get("category", "").strip()
    search = request.args.get("search", "").strip()

    query = Complaint.query.join(User)
    if status_filter:
        query = query.filter(Complaint.status == status_filter)
    if category_filter:
        query = query.filter(Complaint.category == category_filter)
    if search:
        like_term = f"%{search}%"
        query = query.filter(
            db.or_(
                Complaint.title.ilike(like_term),
                Complaint.description.ilike(like_term),
                User.full_name.ilike(like_term),
            )
        )

    items = query.order_by(Complaint.created_at.desc()).all()
    return render_template(
        "admin/complaints.html",
        complaints=items,
        status_filter=status_filter,
        category_filter=category_filter,
        search=search,
    )


@admin_bp.route("/complaints/<int:complaint_id>/update", methods=["POST"])
@role_required("admin")
def update_complaint(complaint_id):
    complaint = Complaint.query.get_or_404(complaint_id)
    new_status = request.form.get("status", "").strip()
    admin_response = request.form.get("admin_response", "").strip()

    if new_status not in ("Open", "In Progress", "Resolved"):
        flash("Invalid complaint status selected.", "danger")
        return redirect(url_for("admin.complaints"))

    complaint.status = new_status
    complaint.admin_response = admin_response or None
    complaint.updated_at = datetime.utcnow()
    db.session.commit()

    flash(f"Complaint #{complaint.id} updated to '{new_status}'.", "success")
    return redirect(url_for("admin.complaints"))


# ---------------- VISITOR MANAGEMENT ----------------
@admin_bp.route("/visitors")
@role_required("admin")
def visitors():
    status_filter = request.args.get("status", "").strip()
    search = request.args.get("search", "").strip()

    query = Visitor.query.join(User)
    if status_filter:
        query = query.filter(Visitor.status == status_filter)
    if search:
        like_term = f"%{search}%"
        query = query.filter(
            db.or_(
                Visitor.visitor_name.ilike(like_term),
                Visitor.purpose.ilike(like_term),
                User.full_name.ilike(like_term),
            )
        )

    items = query.order_by(Visitor.visit_date.desc(), Visitor.created_at.desc()).all()
    return render_template(
        "admin/visitors.html",
        visitors=items,
        status_filter=status_filter,
        search=search,
    )


@admin_bp.route("/visitors/<int:visitor_id>/decision", methods=["POST"])
@role_required("admin")
def decide_visitor(visitor_id):
    visitor = Visitor.query.get_or_404(visitor_id)
    decision = request.form.get("decision", "").strip()
    admin_note = request.form.get("admin_note", "").strip()

    if decision not in ("Approved", "Rejected", "Pending"):
        flash("Invalid visitor decision.", "danger")
        return redirect(url_for("admin.visitors"))

    visitor.status = decision
    visitor.admin_note = admin_note or None
    db.session.commit()

    flash(f"Visitor '{visitor.visitor_name}' marked as {decision}.", "success")
    return redirect(url_for("admin.visitors"))


# ---------------- MAINTENANCE TRACKING ----------------
@admin_bp.route("/maintenance")
@role_required("admin")
def maintenance():
    status_filter = request.args.get("status", "").strip()
    month_filter = request.args.get("month", "").strip()
    search = request.args.get("search", "").strip()

    query = MaintenanceRecord.query.join(User)
    if status_filter:
        query = query.filter(MaintenanceRecord.status == status_filter)
    if month_filter:
        query = query.filter(MaintenanceRecord.billing_month == month_filter)
    if search:
        like_term = f"%{search}%"
        query = query.filter(
            db.or_(
                User.full_name.ilike(like_term),
                MaintenanceRecord.billing_month.ilike(like_term),
            )
        )

    records = query.order_by(MaintenanceRecord.due_date.desc(), MaintenanceRecord.id.desc()).all()
    months = [
        r[0]
        for r in db.session.query(MaintenanceRecord.billing_month)
        .distinct()
        .order_by(MaintenanceRecord.billing_month.desc())
        .all()
    ]
    residents = User.query.filter_by(role="resident").order_by(User.full_name.asc()).all()

    return render_template(
        "admin/maintenance.html",
        records=records,
        months=months,
        residents=residents,
        status_filter=status_filter,
        month_filter=month_filter,
        search=search,
    )


@admin_bp.route("/maintenance/<int:record_id>/toggle", methods=["POST"])
@role_required("admin")
def toggle_maintenance(record_id):
    record = MaintenanceRecord.query.get_or_404(record_id)
    new_status = request.form.get("status", "").strip()

    if new_status not in ("Paid", "Pending"):
        new_status = "Paid" if record.status == "Pending" else "Pending"

    record.status = new_status
    record.paid_at = datetime.utcnow() if new_status == "Paid" else None
    db.session.commit()

    flash(
        f"Maintenance record for {record.resident.full_name} ({record.billing_month}) marked as {new_status}.",
        "success",
    )
    return redirect(url_for("admin.maintenance"))


@admin_bp.route("/maintenance/add", methods=["POST"])
@role_required("admin")
def add_maintenance():
    resident_id = request.form.get("resident_id", "").strip()
    billing_month = request.form.get("billing_month", "").strip()
    amount_raw = request.form.get("amount", "").strip()
    due_date_raw = request.form.get("due_date", "").strip()
    notes = request.form.get("notes", "").strip()

    if not all([resident_id, billing_month, amount_raw, due_date_raw]):
        flash("Please fill in all required maintenance charge fields.", "danger")
        return redirect(url_for("admin.maintenance"))

    resident = User.query.filter_by(id=resident_id, role="resident").first()
    if not resident:
        flash("Selected resident not found.", "danger")
        return redirect(url_for("admin.maintenance"))

    try:
        amount = float(amount_raw)
        if amount <= 0:
            raise ValueError()
    except ValueError:
        flash("Amount must be a positive number.", "danger")
        return redirect(url_for("admin.maintenance"))

    due_date = parse_date_safe(due_date_raw)
    if not due_date:
        flash("Please enter a valid due date.", "danger")
        return redirect(url_for("admin.maintenance"))

    record = MaintenanceRecord(
        resident_id=resident.id,
        billing_month=billing_month,
        amount=amount,
        due_date=due_date,
        status="Pending",
        notes=notes or None,
    )
    db.session.add(record)
    db.session.commit()

    flash(f"Added maintenance charge of ₹{amount:,.2f} for {resident.full_name}.", "success")
    return redirect(url_for("admin.maintenance"))


# ---------------- ANNOUNCEMENTS ----------------
@admin_bp.route("/announcements")
@role_required("admin")
def announcements():
    items = Announcement.query.order_by(Announcement.created_at.desc()).all()
    return render_template("admin/announcements.html", announcements=items)


@admin_bp.route("/announcements/create", methods=["POST"])
@role_required("admin")
def create_announcement():
    admin = get_current_user()
    title = request.form.get("title", "").strip()
    category = request.form.get("category", "General").strip()
    priority = request.form.get("priority", "Normal").strip()
    content = request.form.get("content", "").strip()

    if not title or not content:
        flash("Announcement title and content are required.", "danger")
        return redirect(url_for("admin.announcements"))

    item = Announcement(
        title=title,
        category=category or "General",
        priority=priority if priority in ("Normal", "Important") else "Normal",
        content=content,
        created_by=admin.id,
    )
    db.session.add(item)
    db.session.commit()
    flash("Community announcement published.", "success")
    return redirect(url_for("admin.announcements"))


@admin_bp.route("/announcements/<int:ann_id>/edit", methods=["POST"])
@role_required("admin")
def edit_announcement(ann_id):
    item = Announcement.query.get_or_404(ann_id)
    title = request.form.get("title", "").strip()
    category = request.form.get("category", "General").strip()
    priority = request.form.get("priority", "Normal").strip()
    content = request.form.get("content", "").strip()

    if not title or not content:
        flash("Announcement title and content cannot be empty.", "danger")
        return redirect(url_for("admin.announcements"))

    item.title = title
    item.category = category or "General"
    item.priority = priority if priority in ("Normal", "Important") else "Normal"
    item.content = content
    item.updated_at = datetime.utcnow()
    db.session.commit()

    flash("Announcement updated.", "success")
    return redirect(url_for("admin.announcements"))


@admin_bp.route("/announcements/<int:ann_id>/delete", methods=["POST"])
@role_required("admin")
def delete_announcement(ann_id):
    item = Announcement.query.get_or_404(ann_id)
    db.session.delete(item)
    db.session.commit()
    flash("Announcement removed.", "info")
    return redirect(url_for("admin.announcements"))


# ---------------- FACILITY BOOKINGS ----------------
@admin_bp.route("/bookings")
@role_required("admin")
def bookings():
    status_filter = request.args.get("status", "").strip()
    facility_filter = request.args.get("facility", "").strip()

    query = FacilityBooking.query.join(User)
    if status_filter:
        query = query.filter(FacilityBooking.status == status_filter)
    if facility_filter:
        query = query.filter(FacilityBooking.facility_name == facility_filter)

    items = query.order_by(FacilityBooking.booking_date.desc(), FacilityBooking.created_at.desc()).all()
    facilities = [
        "Clubhouse",
        "Community Hall",
        "Badminton Court",
        "Swimming Pool Deck",
        "Rooftop Lounge",
    ]
    return render_template(
        "admin/bookings.html",
        bookings=items,
        facilities=facilities,
        status_filter=status_filter,
        facility_filter=facility_filter,
    )


@admin_bp.route("/bookings/<int:booking_id>/decision", methods=["POST"])
@role_required("admin")
def decide_booking(booking_id):
    booking = FacilityBooking.query.get_or_404(booking_id)
    decision = request.form.get("decision", "").strip()
    admin_note = request.form.get("admin_note", "").strip()

    if decision not in ("Approved", "Rejected", "Pending"):
        flash("Invalid booking decision.", "danger")
        return redirect(url_for("admin.bookings"))

    booking.status = decision
    booking.admin_note = admin_note or None
    db.session.commit()

    flash(f"Booking for {booking.facility_name} marked as {decision}.", "success")
    return redirect(url_for("admin.bookings"))
