# Smart Apartment and Community Platform

A polished, responsive demo web application built with **Python Flask**, **Bootstrap 5**, **Chart.js**, and **SQLAlchemy** (supporting **MySQL** with an automatic **SQLite local fallback**). Designed for college project presentations to demonstrate how apartment communities can centralize resident records, complaints, visitor pre-registrations, monthly maintenance tracking, announcements, and facility bookings.

> **Demo Scope Notice:** All accounts, residents, and records are fictional sample data. Online payment processing, physical gate/visitor-access hardware integrations, chat, biometric access, and smart-home controls are intentionally excluded.

---

## Tech Stack

- **Backend:** Python, Flask, Flask-SQLAlchemy, PyMySQL
- **Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5.3, Bootstrap Icons
- **Charts:** Chart.js 4.4
- **Database:** MySQL (configurable) or SQLite (default local fallback)

---

## Project Structure

```text
project/
├── app.py                  # Flask application factory & entry point
├── config.py               # Environment-driven MySQL / SQLite configuration
├── models.py               # SQLAlchemy database models
├── seed.py                 # Fictional sample-data seeder (idempotent)
├── requirements.txt        # Python dependencies
├── .env.example            # Example environment variables
├── routes/
│   ├── auth.py             # Login, one-click role selector, logout
│   ├── admin.py            # Admin dashboard & management routes
│   ├── resident.py         # Resident dashboard & self-service routes
│   └── helpers.py          # Auth decorators and date helpers
├── static/
│   ├── css/style.css       # Custom responsive & accessible styles
│   └── js/main.js          # Bootstrap validation & alert helpers
└── templates/
    ├── base.html           # Responsive sidebar & topbar layout
    ├── login.html          # Role selector & demo sign-in page
    ├── admin/              # Admin templates
    ├── resident/           # Resident templates
    └── errors/             # 404 & 500 error pages
```

---

## Setup & Installation

### 1. Create a Virtual Environment & Install Dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Database Configuration

#### Option A: SQLite Local Fallback (Default — Zero Setup)
By default, `DB_TYPE=sqlite` is used. On first startup, the app automatically creates `instance/apartment_community.db` and seeds it with sample data.

#### Option B: Switching to MySQL
1. Create a MySQL database (e.g., `smart_apartment_db`):
   ```sql
   CREATE DATABASE smart_apartment_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
2. Copy `.env.example` to `.env` and update the MySQL settings:
   ```env
   DB_TYPE=mysql
   MYSQL_HOST=127.0.0.1
   MYSQL_PORT=3306
   MYSQL_USER=root
   MYSQL_PASSWORD=your_mysql_password
   MYSQL_DATABASE=smart_apartment_db
   ```
3. Start the Flask application; tables and sample data will be initialized automatically.

### 3. Run the Application

```powershell
python app.py
```

Open your browser to: **http://127.0.0.1:5000**

---

## Demo Accounts & Role Selector

On the login page, you can use the **Quick Demo Role Selector** buttons (`Enter as Admin` or `Enter as Resident`, or pick any sample resident from the dropdown), or sign in manually with:

| Role | Username | Password | Unit / Notes |
| :--- | :--- | :--- | :--- |
| **Administrator** | `admin.demo` | `admin123` | Community Management Office |
| **Resident** | `resident.aarav` | `resident123` | Block A, Unit A-302 |
| **Resident** | `resident.priya` | `resident123` | Block A, Unit A-104 |
| **Resident** | `resident.rohan` | `resident123` | Block B, Unit B-205 |
| **Resident** | `resident.sneha` | `resident123` | Block B, Unit B-401 |
| **Resident** | `resident.vikram` | `resident123` | Block C, Unit C-102 |

---

## Demo Presentation Walkthrough

1. **Resident Workflow (`resident.aarav`):**
   - Click **Enter as Resident** on the login page.
   - Review apartment profile details (`Block A • Unit A-302`) and summary cards.
   - Go to **My Complaints**, submit a new complaint, and verify it appears with status `Open`.
   - Go to **Register Visitor**, add an expected guest, and verify it appears as `Pending`.
   - Check **Maintenance Dues**, **Announcements**, and request a **Facility Booking**.
2. **Administrator Workflow (`admin.demo`):**
   - Click **Switch Role / Sign Out** in the sidebar, then click **Enter as Admin**.
   - View the **Dashboard** summary cards and **Chart.js** visualizations.
   - Open **Complaints** to update the newly submitted ticket to `In Progress` or `Resolved` with an administrator response.
   - Open **Visitors** and **Facility Bookings** to `Approve` or `Reject` pending requests.
   - Open **Maintenance** to mark a `Pending` charge as `Paid`.
   - Open **Announcements** to publish a new community notice and **Residents** to add/edit a demo resident.
3. **Verify Persistence:**
   - Switch back to `resident.aarav` to confirm the updated complaint response, approved visitor pass, payment status, and new announcement are all reflected from the database.
