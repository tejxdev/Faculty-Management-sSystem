from flask import Flask, render_template, request, redirect, url_for, session, flash
from functools import wraps
import os
from db_config import get_db_connection, init_db
from datetime import date

app = Flask(__name__)
# Use a secret key for session signing. You can set SECRET_KEY env var for production.
app.secret_key = os.environ.get('SECRET_KEY', 'change_this_dev_secret')

# Admin credentials (set via env vars in production). Defaults are for development only.
ADMIN_USER = os.environ.get('ADMIN_USER', 'admin')
ADMIN_PASS = os.environ.get('ADMIN_PASS', 'admin123')

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in'):
            flash('Please log in to access that page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route("/")
def index():
    # If already logged in, take admin to faculty list; otherwise show login first
    if session.get('logged_in'):
        return redirect(url_for('view_faculty'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == ADMIN_USER and password == ADMIN_PASS:
            session['logged_in'] = True
            session['username'] = username
            flash('Logged in successfully.', 'success')
            return redirect(url_for('view_faculty'))
        else:
            flash('Invalid credentials.', 'danger')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route("/add", methods=["GET", "POST"])
@login_required
def add_faculty():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        department = request.form["department"]
        phone = request.form["phone"]
        qualification = request.form["qualification"]

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO faculty (name,email,department,phone,qualification) VALUES (%s,%s,%s,%s,%s)",
            (name, email, department, phone, qualification)
        )
        conn.commit()
        conn.close()
        return redirect("/view")

    return render_template("add_faculty.html")

@app.route("/view")
@login_required
def view_faculty():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM faculty")
    data = cursor.fetchall()
    conn.close()
    return render_template("view_faculty.html", faculty=data)

@app.route("/delete/<int:id>")
@login_required
def delete_faculty(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM faculty WHERE id=%s", (id,))
    conn.commit()
    conn.close()
    return redirect("/view")

@app.route("/update/<int:id>", methods=["GET", "POST"])
@login_required
def update_faculty(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        department = request.form["department"]
        phone = request.form["phone"]
        qualification = request.form["qualification"]

        cursor.execute("""
            UPDATE faculty SET name=%s,email=%s,department=%s,phone=%s,qualification=%s WHERE id=%s
        """, (name, email, department, phone, qualification, id))
        conn.commit()
        conn.close()
        return redirect("/view")

    cursor.execute("SELECT * FROM faculty WHERE id=%s", (id,))
    data = cursor.fetchone()
    conn.close()
    return render_template("update_faculty.html", faculty=data)


# Attendance routes
@app.route('/attendance/add', methods=['GET', 'POST'])
@login_required
def add_attendance():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id,name FROM faculty")
    faculty_list = cursor.fetchall()

    if request.method == 'POST':
        faculty_id = request.form.get('faculty_id')
        att_date = request.form.get('date') or str(date.today())
        status = request.form.get('status')

        cur = conn.cursor()
        cur.execute(
            "INSERT INTO attendance (faculty_id,att_date,status) VALUES (%s,%s,%s)",
            (faculty_id, att_date, status)
        )
        conn.commit()
        conn.close()
        flash('Attendance recorded.', 'success')
        return redirect(url_for('view_attendance'))

    conn.close()
    return render_template('add_attendance.html', faculty=faculty_list)


@app.route('/attendance')
@login_required
def view_attendance():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT a.id,a.faculty_id,a.att_date,a.status,f.name FROM attendance a LEFT JOIN faculty f ON a.faculty_id=f.id ORDER BY a.att_date DESC"
    )
    records = cursor.fetchall()
    conn.close()
    return render_template('view_attendance.html', records=records)


# Salary routes
@app.route('/salary/add', methods=['GET', 'POST'])
@login_required
def add_salary():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id,name FROM faculty")
    faculty_list = cursor.fetchall()

    if request.method == 'POST':
        faculty_id = request.form.get('faculty_id')
        amount = request.form.get('amount')
        month = request.form.get('month')
        paid_date = request.form.get('paid_date') or None
        notes = request.form.get('notes')

        cur = conn.cursor()
        cur.execute(
            "INSERT INTO salary (faculty_id,amount,month,paid_date,notes) VALUES (%s,%s,%s,%s,%s)",
            (faculty_id, amount, month, paid_date, notes)
        )
        conn.commit()
        conn.close()
        flash('Salary record saved.', 'success')
        return redirect(url_for('view_salary'))

    conn.close()
    return render_template('add_salary.html', faculty=faculty_list)


@app.route('/salary')
@login_required
def view_salary():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT s.id,s.faculty_id,s.amount,s.month,s.paid_date,s.notes,s.created_at,f.name FROM salary s LEFT JOIN faculty f ON s.faculty_id=f.id ORDER BY s.created_at DESC"
    )
    records = cursor.fetchall()
    conn.close()
    return render_template('view_salary.html', records=records)

if __name__ == "__main__":
    # Open the login page in the default browser once the server is ready.
    # Avoid opening twice when the Flask reloader is active by checking WERKZEUG_RUN_MAIN.
    import webbrowser
    import threading
    def _open_browser():
        webbrowser.open("http://127.0.0.1:5000/")

    # If running with the reloader, WERKZEUG_RUN_MAIN is set to 'true' in the child process.
    if os.environ.get('WERKZEUG_RUN_MAIN') == 'true' or not os.environ.get('WERKZEUG_RUN_MAIN'):
        # delay slightly to allow the server to start
        # ensure attendance table exists, then open browser
        try:
            init_db()
        except Exception:
            pass
        threading.Timer(1.0, _open_browser).start()

    app.run(debug=True)
