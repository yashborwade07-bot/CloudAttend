from flask import Flask, render_template_string
from db import get_db_connection

app = Flask(__name__)

@app.route("/")
def home():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM employees ORDER BY employee_id")
    employees = cursor.fetchall()

    cursor.execute("""
        SELECT e.employee_name, a.attendance_date,
               a.check_in, a.check_out, a.status
        FROM attendance a
        JOIN employees e ON a.employee_id = e.employee_id
        ORDER BY a.attendance_date DESC
    """)
    attendance = cursor.fetchall()

    cursor.close()
    conn.close()

    present = sum(1 for a in attendance if a["status"] == "Present")

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>CloudAttend Dashboard</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            * { box-sizing: border-box; }
            body {
                margin: 0;
                font-family: Arial, sans-serif;
                background: #f1f5f9;
                color: #1e293b;
            }
            header {
                background: #142d4e;
                color: white;
                padding: 24px 35px;
            }
            header h1 { margin: 0; }
            header p { color: #cbd5e1; margin-bottom: 0; }
            main { max-width: 1100px; margin: 30px auto; padding: 0 20px; }
            .cards {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
                gap: 18px;
                margin-bottom: 30px;
            }
            .card {
                background: white;
                padding: 22px;
                border-radius: 12px;
                box-shadow: 0 2px 8px #00000010;
            }
            .card h2 { margin: 0; font-size: 30px; color: #2563eb; }
            .card p { color: #64748b; margin-bottom: 0; }
            section {
                background: white;
                padding: 22px;
                border-radius: 12px;
                margin-bottom: 25px;
                box-shadow: 0 2px 8px #00000010;
                overflow-x: auto;
            }
            section h2 { margin-top: 0; }
            table { width: 100%; border-collapse: collapse; min-width: 600px; }
            th, td { padding: 13px; text-align: left; border-bottom: 1px solid #e2e8f0; }
            th { background: #eff6ff; color: #1e40af; }
            .present {
                background: #dcfce7;
                color: #166534;
                padding: 5px 12px;
                border-radius: 20px;
                font-weight: bold;
            }
            footer { text-align: center; padding: 20px; color: #64748b; }
        </style>
    </head>
    <body>
        <header>
            <h1>CloudAttend</h1>
            <p>Employee Attendance Management System</p>
        </header>

        <main>
            <h2>Dashboard Overview</h2>

            <div class="cards">
                <div class="card">
                    <h2>{{ employees|length }}</h2>
                    <p>Total Employees</p>
                </div>
                <div class="card">
                    <h2>{{ attendance|length }}</h2>
                    <p>Attendance Records</p>
                </div>
                <div class="card">
                    <h2>{{ present }}</h2>
                    <p>Present Records</p>
                </div>
            </div>

            <section>
                <h2>Employee Details</h2>
                <table>
                    <tr>
                        <th>ID</th><th>Name</th><th>Email</th><th>Department</th>
                    </tr>
                    {% for e in employees %}
                    <tr>
                        <td>{{ e.employee_id }}</td>
                        <td>{{ e.employee_name }}</td>
                        <td>{{ e.email }}</td>
                        <td>{{ e.department }}</td>
                    </tr>
                    {% endfor %}
                </table>
            </section>

            <section>
                <h2>Attendance Details</h2>
                <table>
                    <tr>
                        <th>Employee</th><th>Date</th>
                        <th>Check In</th><th>Check Out</th><th>Status</th>
                    </tr>
                    {% for a in attendance %}
                    <tr>
                        <td>{{ a.employee_name }}</td>
                        <td>{{ a.attendance_date }}</td>
                        <td>{{ a.check_in }}</td>
                        <td>{{ a.check_out }}</td>
                        <td><span class="present">{{ a.status }}</span></td>
                    </tr>
                    {% endfor %}
                </table>
            </section>
        </main>

        <footer>CloudAttend | AWS Cloud Project</footer>
    </body>
    </html>
    """, employees=employees, attendance=attendance, present=present)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
