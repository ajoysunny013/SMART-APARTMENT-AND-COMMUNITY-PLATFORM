from datetime import date, datetime, timedelta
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


def seed_database() -> None:
    """Populate the database with realistic fictional demo data if empty."""
    if User.query.first() is not None:
        return

    today = date.today()

    # 1. Sample Administrator
    admin = User(
        username="admin.demo",
        role="admin",
        full_name="Ananya Sharma (Demo Admin)",
        email="admin.demo@example.com",
        phone="555-0100",
    )
    admin.set_password("admin123")
    db.session.add(admin)

    # 2. Sample Residents (fictional)
    resident_specs = [
        {
            "username": "resident.aarav",
            "full_name": "Aarav Mehta (Sample Resident)",
            "email": "aarav.mehta@example.com",
            "phone": "555-0101",
            "block": "Block A",
            "unit_number": "A-302",
            "floor": 3,
            "occupancy_type": "Owner",
            "family_members": 3,
            "move_in_date": date(2024, 5, 15),
            "emergency_contact": "Kavita Mehta (555-0191)",
        },
        {
            "username": "resident.priya",
            "full_name": "Priya Nair (Sample Resident)",
            "email": "priya.nair@example.com",
            "phone": "555-0102",
            "block": "Block A",
            "unit_number": "A-104",
            "floor": 1,
            "occupancy_type": "Tenant",
            "family_members": 2,
            "move_in_date": date(2025, 2, 1),
            "emergency_contact": "Suresh Nair (555-0192)",
        },
        {
            "username": "resident.rohan",
            "full_name": "Rohan Kapoor (Sample Resident)",
            "email": "rohan.kapoor@example.com",
            "phone": "555-0103",
            "block": "Block B",
            "unit_number": "B-205",
            "floor": 2,
            "occupancy_type": "Owner",
            "family_members": 4,
            "move_in_date": date(2023, 11, 10),
            "emergency_contact": "Neha Kapoor (555-0193)",
        },
        {
            "username": "resident.sneha",
            "full_name": "Sneha Iyer (Sample Resident)",
            "email": "sneha.iyer@example.com",
            "phone": "555-0104",
            "block": "Block B",
            "unit_number": "B-401",
            "floor": 4,
            "occupancy_type": "Tenant",
            "family_members": 1,
            "move_in_date": date(2025, 8, 20),
            "emergency_contact": "Ramesh Iyer (555-0194)",
        },
        {
            "username": "resident.vikram",
            "full_name": "Vikram Joshi (Sample Resident)",
            "email": "vikram.joshi@example.com",
            "phone": "555-0105",
            "block": "Block C",
            "unit_number": "C-102",
            "floor": 1,
            "occupancy_type": "Owner",
            "family_members": 3,
            "move_in_date": date(2024, 1, 5),
            "emergency_contact": "Pooja Joshi (555-0195)",
        },
    ]

    residents = []
    for spec in resident_specs:
        user = User(
            username=spec["username"],
            role="resident",
            full_name=spec["full_name"],
            email=spec["email"],
            phone=spec["phone"],
        )
        user.set_password("resident123")
        db.session.add(user)
        db.session.flush()

        profile = ResidentProfile(
            user_id=user.id,
            block=spec["block"],
            unit_number=spec["unit_number"],
            floor=spec["floor"],
            occupancy_type=spec["occupancy_type"],
            family_members=spec["family_members"],
            move_in_date=spec["move_in_date"],
            status="Active",
            emergency_contact=spec["emergency_contact"],
        )
        db.session.add(profile)
        residents.append(user)

    db.session.flush()

    # 3. Sample Complaints
    complaints = [
        Complaint(
            resident_id=residents[0].id,
            title="Kitchen sink water pressure is low",
            category="Plumbing",
            priority="Medium",
            description="Since yesterday morning, the cold water tap in the kitchen has noticeably reduced pressure.",
            status="Open",
            admin_response=None,
            created_at=datetime.utcnow() - timedelta(days=1),
        ),
        Complaint(
            resident_id=residents[0].id,
            title="Corridor LED light flickering near A-302",
            category="Electrical",
            priority="Low",
            description="The ceiling light outside unit A-302 flickers continuously in the evening.",
            status="Resolved",
            admin_response="Maintenance electrician replaced the faulty driver on the 3rd floor corridor fixture.",
            created_at=datetime.utcnow() - timedelta(days=6),
        ),
        Complaint(
            resident_id=residents[1].id,
            title="Visitor parking slot blocked by unmarked vehicle",
            category="Parking",
            priority="High",
            description="A silver sedan without a community sticker has been parked in Visitor Slot V-2 for two days.",
            status="In Progress",
            admin_response="Security team has placed a notice and is tracing the vehicle owner.",
            created_at=datetime.utcnow() - timedelta(days=2),
        ),
        Complaint(
            resident_id=residents[2].id,
            title="Block B elevator intercom button unresponsive",
            category="Electrical",
            priority="High",
            description="The emergency intercom button inside Block B lift #1 does not chime when pressed.",
            status="Open",
            admin_response=None,
            created_at=datetime.utcnow() - timedelta(hours=12),
        ),
        Complaint(
            resident_id=residents[3].id,
            title="Garbage chute door latch loose on 4th floor",
            category="Housekeeping",
            priority="Medium",
            description="The latch on the 4th-floor utility room chute door does not close firmly.",
            status="Resolved",
            admin_response="Housekeeping supervisor tightened the hinge and replaced the magnetic latch.",
            created_at=datetime.utcnow() - timedelta(days=8),
        ),
        Complaint(
            resident_id=residents[4].id,
            title="Main gate boom barrier slow during peak hours",
            category="Security",
            priority="Low",
            description="Evening entry queue backs up slightly around 7 PM.",
            status="In Progress",
            admin_response="Vendor scheduled for routine sensor calibration this Friday.",
            created_at=datetime.utcnow() - timedelta(days=3),
        ),
    ]
    db.session.add_all(complaints)

    # 4. Sample Visitors
    visitors = [
        Visitor(
            resident_id=residents[0].id,
            visitor_name="Siddharth Rao",
            visitor_phone="555-0210",
            visit_date=today + timedelta(days=1),
            purpose="Family dinner visit",
            status="Pending",
        ),
        Visitor(
            resident_id=residents[0].id,
            visitor_name="Metro Appliance Service",
            visitor_phone="555-0211",
            visit_date=today,
            purpose="Washing machine inspection",
            status="Approved",
            admin_note="Gate pass issued for 2:00 PM - 4:00 PM.",
        ),
        Visitor(
            resident_id=residents[1].id,
            visitor_name="Nisha Verma",
            visitor_phone="555-0212",
            visit_date=today + timedelta(days=2),
            purpose="Project study meetup",
            status="Pending",
        ),
        Visitor(
            resident_id=residents[2].id,
            visitor_name="QuickFix Carpentry",
            visitor_phone="555-0213",
            visit_date=today - timedelta(days=1),
            purpose="Wardrobe hinge repair",
            status="Approved",
            admin_note="Verified at main gate.",
        ),
        Visitor(
            resident_id=residents[3].id,
            visitor_name="Unscheduled Courier Van",
            visitor_phone="555-0214",
            visit_date=today,
            purpose="Late night furniture drop-off",
            status="Rejected",
            admin_note="Heavy delivery vehicles are not permitted after 8:00 PM.",
        ),
    ]
    db.session.add_all(visitors)

    # 5. Sample Maintenance Records (Current & Previous Month)
    current_month_label = today.strftime("%B %Y")
    prev_month_date = (today.replace(day=1) - timedelta(days=1))
    prev_month_label = prev_month_date.strftime("%B %Y")

    maintenance_records = [
        # Current month
        MaintenanceRecord(
            resident_id=residents[0].id,
            billing_month=current_month_label,
            amount=3200.00,
            due_date=today.replace(day=10) if today.day <= 10 else today + timedelta(days=5),
            status="Pending",
            notes="Monthly HOA, water, and common area upkeep",
        ),
        MaintenanceRecord(
            resident_id=residents[1].id,
            billing_month=current_month_label,
            amount=2800.00,
            due_date=today.replace(day=10) if today.day <= 10 else today + timedelta(days=5),
            status="Paid",
            paid_at=datetime.utcnow() - timedelta(days=2),
            notes="Monthly HOA and common area upkeep",
        ),
        MaintenanceRecord(
            resident_id=residents[2].id,
            billing_month=current_month_label,
            amount=3500.00,
            due_date=today.replace(day=10) if today.day <= 10 else today + timedelta(days=5),
            status="Pending",
            notes="Monthly HOA, 2-car parking, and clubhouse upkeep",
        ),
        MaintenanceRecord(
            resident_id=residents[3].id,
            billing_month=current_month_label,
            amount=2800.00,
            due_date=today.replace(day=10) if today.day <= 10 else today + timedelta(days=5),
            status="Paid",
            paid_at=datetime.utcnow() - timedelta(days=4),
            notes="Monthly HOA and common area upkeep",
        ),
        MaintenanceRecord(
            resident_id=residents[4].id,
            billing_month=current_month_label,
            amount=3200.00,
            due_date=today.replace(day=10) if today.day <= 10 else today + timedelta(days=5),
            status="Pending",
            notes="Monthly HOA, water, and common area upkeep",
        ),
        # Previous month (all paid except one for realism)
        MaintenanceRecord(
            resident_id=residents[0].id,
            billing_month=prev_month_label,
            amount=3200.00,
            due_date=prev_month_date.replace(day=10),
            status="Paid",
            paid_at=datetime.utcnow() - timedelta(days=28),
            notes="Previous month maintenance",
        ),
        MaintenanceRecord(
            resident_id=residents[1].id,
            billing_month=prev_month_label,
            amount=2800.00,
            due_date=prev_month_date.replace(day=10),
            status="Paid",
            paid_at=datetime.utcnow() - timedelta(days=27),
            notes="Previous month maintenance",
        ),
        MaintenanceRecord(
            resident_id=residents[2].id,
            billing_month=prev_month_label,
            amount=3500.00,
            due_date=prev_month_date.replace(day=10),
            status="Paid",
            paid_at=datetime.utcnow() - timedelta(days=25),
            notes="Previous month maintenance",
        ),
    ]
    db.session.add_all(maintenance_records)

    # 6. Sample Announcements
    announcements = [
        Announcement(
            title="Annual Overhead Water Tank Cleaning Schedule",
            category="Maintenance",
            priority="Important",
            content="Overhead water tanks for Blocks A, B, and C will be cleaned this Saturday between 10:00 AM and 1:00 PM. Please store sufficient water in advance.",
            created_by=admin.id,
            created_at=datetime.utcnow() - timedelta(days=1),
        ),
        Announcement(
            title="Winter Community Potluck & Cultural Evening",
            category="Event",
            priority="Normal",
            content="Join your neighbors at the Community Hall this Sunday at 6:00 PM for music, games, and a community potluck dinner.",
            created_by=admin.id,
            created_at=datetime.utcnow() - timedelta(days=3),
        ),
        Announcement(
            title="Updated Visitor Gate Verification Guidelines",
            category="Safety",
            priority="Important",
            content="Residents are requested to pre-register expected guests and service technicians in the portal to speed up entry at the main gate.",
            created_by=admin.id,
            created_at=datetime.utcnow() - timedelta(days=5),
        ),
    ]
    db.session.add_all(announcements)

    # 7. Sample Facility Bookings
    bookings = [
        FacilityBooking(
            resident_id=residents[0].id,
            facility_name="Badminton Court",
            booking_date=today + timedelta(days=2),
            time_slot="06:00 PM - 07:00 PM",
            purpose="Evening doubles match",
            status="Approved",
            admin_note="Court #1 reserved.",
        ),
        FacilityBooking(
            resident_id=residents[1].id,
            facility_name="Community Hall",
            booking_date=today + timedelta(days=6),
            time_slot="04:00 PM - 08:00 PM",
            purpose="Small family birthday gathering",
            status="Pending",
        ),
        FacilityBooking(
            resident_id=residents[2].id,
            facility_name="Clubhouse",
            booking_date=today + timedelta(days=4),
            time_slot="10:00 AM - 12:00 PM",
            purpose="Weekend book club meetup",
            status="Pending",
        ),
        FacilityBooking(
            resident_id=residents[3].id,
            facility_name="Rooftop Lounge",
            booking_date=today - timedelta(days=2),
            time_slot="07:00 PM - 09:00 PM",
            purpose="Acoustic guitar practice",
            status="Rejected",
            admin_note="Rooftop Lounge was closed for waterproofing maintenance.",
        ),
    ]
    db.session.add_all(bookings)

    db.session.commit()
