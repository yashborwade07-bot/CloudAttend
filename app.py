from flask import Flask, render_template_string, request, redirect, url_for, flash
from db import get_db_connection
from datetime import datetime
from zoneinfo import ZoneInfo
import os

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "cloudattend-demo-key")
IST = ZoneInfo("Asia/Kolkata")

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CloudAttend | HR Management</title>
<style>
* { box-sizing: border-box; }
:root {
    --bg: #0b1120;
    --sidebar: #101a2e;
    --panel: #151f32;
    --light: #1b2940;
    --border: #26364e;
    --text: #f1f5f9;
    --muted: #94a3b8;
    --blue: #3b82f6;
}
body {
    margin: 0;
    font-family: Arial, sans-serif;
    background: var(--bg);
    color: var(--text);
}
.layout { display: flex; min-height: 100vh; }
.sidebar {
    width: 245px;
    background: var(--sidebar);
    border-right: 1px solid var(--border);
    padding: 28px 18px;
    position: fixed;
    top: 0; bottom: 0; left: 0;
}
.brand { font-size: 23px; font-weight: 800; }
.brand span { color: var(--blue); }
.brand-subtitle {
    color: var(--muted);
    font-size: 11px;
    margin: 7px 0 42px;
    letter-spacing: 1px;
}
.nav-label {
    color: #64748b;
    font-size: 10px;
    font-weight: bold;
    margin: 25px 10px 12px;
}
.nav-link {
    display: block;
    padding: 13px;
    margin: 5px 0;
    color: var(--muted);
    text-decoration: none;
    border-radius: 9px;
    font-size: 14px;
}
.nav-link:hover, .nav-link.active {
    background: #1e3a64;
    color: white;
}
.sidebar-footer {
    position: absolute;
    bottom: 25px;
    color: var(--muted);
    font-size: 12px;
}
.main {
    margin-left: 245px;
    width: calc(100% - 245px);
    padding: 30px 36px;
}
.topbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 15px;
    margin-bottom: 35px;
}
.topbar h1 { font-size: 25px; margin: 0 0 7px; }
.subtitle, .welcome p { color: var(--muted); font-size: 13px; }
.admin {
    background: var(--panel);
    border: 1px solid var(--border);
    padding: 11px 15px;
    border-radius: 9px;
    font-size: 13px;
}
.admin span { color: #22c55e; }
.welcome { margin-bottom: 25px; }
.welcome h2 { font-size: 19px; margin-bottom: 7px; }
.stats {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 18px;
    margin-bottom: 28px;
}
.stat-card {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 13px;
    padding: 22px;
}
.stat-top {
    display: flex;
    justify-content: space-between;
    color: var(--muted);
    font-size: 13px;
}
.stat-icon {
    background: #1e3a64;
    color: #60a5fa;
    border-radius: 9px;
    padding: 9px;
}
.stat-number { font-size: 30px; font-weight: bold; margin-top: 17px; }
.stat-note { color: var(--muted); font-size: 11px; margin-top: 6px; }
.section {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 13px;
    padding: 23px;
    margin-bottom: 23px;
    scroll-margin-top: 20px;
}
.section-heading {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    margin-bottom: 20px;
}
.section-heading h2 { font-size: 17px; margin: 0; }
.section-heading p { color: var(--muted); font-size: 12px; margin: 6px 0 0; }
.count {
    background: #1e3a64;
    color: #93c5fd;
    padding: 6px 11px;
    border-radius: 20px;
    font-size: 11px;
}
.table-wrap { width: 100%; overflow-x: auto; }
table { width: 100%; border-collapse: collapse; min-width: 620px; }
th {
    text-align: left;
    padding: 13px 12px;
    background: var(--light);
    color: var(--muted);
    font-size: 11px;
    text-transform: uppercase;
}
td {
    padding: 15px 12px;
    border-bottom: 1px solid var(--border);
    font-size: 13px;
}
tr:last-child td { border-bottom: none; }
.employee-name { font-weight: 600; }
.email { color: var(--muted); font-size: 12px; }
.department { color: #cbd5e1; }
.btn {
    border: none;
    padding: 9px 13px;
    border-radius: 7px;
    cursor: pointer;
    font-size: 12px;
    font-weight: 600;
    margin: 2px;
}
.checkin { background: #14532d; color: #86efac; }
.checkout { background: #1e3a8a; color: #bfdbfe; }
.btn:hover { filter: brightness(1.25); }
.status {
    display: inline-block;
    background: #14532d;
    color: #86efac;
    padding: 5px 10px;
    border-radius: 20px;
    font-size: 11px;
}
.message {
    padding: 13px 16px;
    margin-bottom: 18px;
    border-radius: 9px;
    background: #14532d;
    color: #bbf7d0;
    font-size: 13px;
}
.message.error { background: #450a0a; color: #fecaca; }
.empty { text-align: center; padding: 30px; color: var(--muted); }
.footer { color: #64748b; font-size: 11px; text-align: center; padding: 15px; }

@media(max-width: 900px) {
    .sidebar { width: 190px; }
    .main { margin-left: 190px; width: calc(100% - 190px); padding: 25px 20px; }
    .stats { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media(max-width: 650px) {
    .sidebar {
        position: relative;
        width: 100%;
        padding: 17px;
        border-right: none;
        border-bottom: 1px solid var(--border);
    }
    .brand-subtitle, .nav-label, .sidebar-footer { display: none; }
    .sidebar nav { display: flex; gap: 5px; overflow-x: auto; margin-top: 15px; }
    .nav-link { white-space: nowrap; padding: 9px 12px; margin: 0; font-size: 12px; }
    .main { margin-left: 0; width: 100%; padding: 22px 14px; }
    .stats { grid-template-columns: 1fr; }
    .topbar { align-items: flex-start; }
    .topbar h1 { font-size: 21px; }
    .section { padding: 15px; }
}
</style>
</head>
<body>
<div class="layout">
<aside class="sidebar">
    <div class="brand">Cloud<span>Attend</span></div>
    <div class="brand-subtitle">WORKFORCE MANAGEMENT</div>
    <div class="nav-label">MAIN MENU</div>
    <nav>
        <a class="nav-link active" href="#dashboard">▦ &nbsp; Dashboard</a>
        <a class="nav-link" href="#attendance">◷ &nbsp; Attendance</a>
        <a class="nav-link" href="#employees">♙ &nbsp; Employees</a>
        <a class="nav-link" href="#records">▤ &nbsp; Records</a>
    </nav>
    <div class="sidebar-footer">CloudAttend HR System<br><br>Powered by AWS Cloud</div>
</aside>

<main class="main" id="dashboard">
<header class="topbar">
    <div>
        <h1>Dashboard Overview</h1>
        <div class="subtitle">Monitor your workforce and attendance.</div>
    </div>
    <div class="admin"><span>●</span> Admin Panel</div>
</header>

<div class="welcome">
    <h2>Welcome to CloudAttend</h2>
    <p>Your employee attendance management workspace.</p>
</div>

{% with messages = get_flashed_messages(with_categories=true) %}
{% for category, message in messages %}
<div class="message {{ 'error' if category == 'error' else '' }}">{{ message }}</div>
{% endfor %}
{% endwith %}

<section class="stats">
    <div class="stat-card">
        <div class="stat-top">Total Employees <span class="stat-icon">♙</span></div>
        <div class="stat-number">{{ employees|length }}</div>
        <div class="stat-note">Registered employees</div>
    </div>
    <div class="stat-card">
        <div class="stat-top">Attendance Records <span class="stat-icon">▤</span></div>
        <div class="stat-number">{{ attendance|length }}</div>
        <div class="stat-note">Total stored records</div>
    </div>
    <div class="stat-card">
        <div class="stat-top">Present Records <span class="stat-icon">✓</span></div>
        <div class="stat-number">{{ present }}</div>
        <div class="stat-note">Records marked present</div>
    </div>
</section>

<section class="section" id="attendance">
    <div class="section-heading">
        <div><h2>Attendance Management</h2><p>Manage employee check-in and check-out.</p></div>
        <span class="count">{{ employees|length }} Employees</span>
    </div>
    <div class="table-wrap">
    <table>
        <thead><tr><th>Employee</th><th>Department</th><th>Attendance Actions</th></tr></thead>
        <tbody>
        {% for e in employees %}
        <tr>
            <td><div class="employee-name">{{ e.employee_name }}</div><div class="email">{{ e.email }}</div></td>
            <td class="department">{{ e.department or '-' }}</td>
            <td>
                <form method="POST" action="/check-in" style="display:inline">
                    <input type="hidden" name="employee_id" value="{{ e.employee_id }}">
                    <button class="btn checkin" type="submit">✓ Check In</button>
                </form>
                <form method="POST" action="/check-out" style="display:inline">
                    <input type="hidden" name="employee_id" value="{{ e.employee_id }}">
                    <button class="btn checkout" type="submit">↗ Check Out</button>
                </form>
            </td>
        </tr>
        {% else %}
        <tr><td colspan="3" class="empty">No employees found.</td></tr>
        {% endfor %}
        </tbody>
    </table>
    </div>
</section>

<section class="section" id="employees">
    <div class="section-heading">
        <div><h2>Employee Directory</h2><p>View registered employee information.</p></div>
        <span class="count">{{ employees|length }} Members</span>
    </div>
    <div class="table-wrap">
    <table>
        <thead><tr><th>Employee ID</th><th>Employee Name</th><th>Email Address</th><th>Department</th></tr></thead>
        <tbody>
        {% for e in employees %}
        <tr>
            <td>#{{ e.employee_id }}</td>
            <td class="employee-name">{{ e.employee_name }}</td>
            <td class="email">{{ e.email }}</td>
            <td class="department">{{ e.department or '-' }}</td>
        </tr>
        {% else %}
        <tr><td colspan="4" class="empty">No employees found.</td></tr>
        {% endfor %}
        </tbody>
    </table>
    </div>
</section>

<section class="section" id="records">
    <div class="section-heading">
        <div><h2>Recent Attendance Records</h2><p>Review employee attendance history.</p></div>
        <span class="count">{{ attendance|length }} Records</span>
    </div>
    <div class="table-wrap">
    <table>
        <thead><tr><th>Employee</th><th>Date</th><th>Check In</th><th>Check Out</th><th>Status</th></tr></thead>
        <tbody>
        {% for a in attendance %}
        <tr>
            <td class="employee-name">{{ a.employee_name }}</td>
            <td>{{ a.attendance_date }}</td>
            <td>{{ a.check_in or '-' }}</td>
            <td>{{ a.check_out or '-' }}</td>
            <td><span class="status">{{ a.status or 'Present' }}</span></td>
        </tr>
        {% else %}
        <tr><td colspan="5" class="empty">No attendance records found.</td></tr>
        {% endfor %}
        </tbody>
    </table>
    </div>
</section>

<div class="footer">CloudAttend © 2026 | Employee Attendance Management System | AWS Cloud</div>
</main>
</div>
</body>
</html>
"""

@app.route("/")
def home():
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM employees ORDER BY employee_id")
        employees = cursor.fetchall()

        cursor.execute("""
            SELECT e.employee_name, a.attendance_date,
                   a.check_in, a.check_out, a.status
            FROM attendance a
            JOIN employees e ON a.employee_id = e.employee_id
            ORDER BY a.attendance_date DESC, a.attendance_id DESC
        """)
        attendance = cursor.fetchall()
        present = sum(1 for a in attendance if a["status"] == "Present")

        return render_template_string(
            HTML, employees=employees,
            attendance=attendance, present=present
        )
    finally:
        conn.close()


@app.route("/check-in", methods=["POST"])
def check_in():
    employee_id = request.form.get("employee_id", type=int)
    if not employee_id:
        flash("Invalid employee selection.", "error")
        return redirect(url_for("home"))

    now = datetime.now(IST)
    today = now.date()
    current_time = now.strftime("%H:%M:%S")
    conn = get_db_connection()

    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT employee_id FROM employees WHERE employee_id=%s",
            (employee_id,)
        )
        if not cursor.fetchone():
            flash("Employee not found.", "error")
            return redirect(url_for("home"))

        cursor.execute("""
            SELECT attendance_id, check_in FROM attendance
            WHERE employee_id=%s AND attendance_date=%s
        """, (employee_id, today))
        record = cursor.fetchone()

        if record and record["check_in"]:
            flash("This employee has already checked in today.", "error")
        elif record:
            cursor.execute("""
                UPDATE attendance SET check_in=%s, status='Present'
                WHERE attendance_id=%s
            """, (current_time, record["attendance_id"]))
            conn.commit()
            flash("Check In successful!", "success")
        else:
            cursor.execute("""
                INSERT INTO attendance
                (employee_id, attendance_date, check_in, status)
                VALUES (%s, %s, %s, 'Present')
            """, (employee_id, today, current_time))
            conn.commit()
            flash("Check In successful! Attendance saved.", "success")
    except Exception:
        conn.rollback()
        flash("Database error while checking in. Please try again.", "error")
    finally:
        conn.close()

    return redirect(url_for("home"))


@app.route("/check-out", methods=["POST"])
def check_out():
    employee_id = request.form.get("employee_id", type=int)
    if not employee_id:
        flash("Invalid employee selection.", "error")
        return redirect(url_for("home"))

    now = datetime.now(IST)
    today = now.date()
    current_time = now.strftime("%H:%M:%S")
    conn = get_db_connection()

    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT attendance_id, check_in, check_out
            FROM attendance
            WHERE employee_id=%s AND attendance_date=%s
        """, (employee_id, today))
        record = cursor.fetchone()

        if not record or not record["check_in"]:
            flash("Please Check In before Check Out.", "error")
        elif record["check_out"]:
            flash("This employee has already checked out today.", "error")
        else:
            cursor.execute("""
                UPDATE attendance SET check_out=%s
                WHERE attendance_id=%s
            """, (current_time, record["attendance_id"]))
            conn.commit()
            flash("Check Out successful! Attendance updated.", "success")
    except Exception:
        conn.rollback()
        flash("Database error while checking out. Please try again.", "error")
    finally:
        conn.close()

    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
