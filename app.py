import os
import sqlite3
import secrets
from datetime import datetime
from functools import wraps
from flask import (Flask, render_template, request, redirect,
                   url_for, session, flash, g, jsonify)
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)          # change to a fixed string in prod

BASE_DIR        = os.path.dirname(os.path.abspath(__file__))
DATABASE        = os.path.join(BASE_DIR, "database.db")
UPLOAD_FOLDER   = os.path.join(BASE_DIR, "uploads")
ALLOWED_EXT     = {"png", "jpg", "jpeg", "gif", "webp", "pdf"}
MAX_CONTENT_LEN = 5 * 1024 * 1024               # 5 MB

app.config["UPLOAD_FOLDER"]    = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LEN

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA journal_mode=WAL")
    return g.db

@app.teardown_appcontext
def close_db(exc=None):
    db = g.pop("db", None)
    if db:
        db.close()

def init_db():
    db = get_db()
    db.executescript("""
        CREATE TABLE IF NOT EXISTS bookings (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            name          TEXT    NOT NULL,
            phone         TEXT    NOT NULL,
            email         TEXT    NOT NULL,
            city          TEXT    NOT NULL,
            session_type  TEXT    NOT NULL,
            screenshot    TEXT,
            status        TEXT    NOT NULL DEFAULT 'pending',
            created_at    TEXT    NOT NULL
        );

        CREATE TABLE IF NOT EXISTS admins (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT    UNIQUE NOT NULL,
            password_hash TEXT    NOT NULL
        );
    """)
    db.commit()

    # seed default admin if none exists
    existing = db.execute("SELECT id FROM admins LIMIT 1").fetchone()
    if not existing:
        pw = generate_password_hash("admin123")
        db.execute("INSERT INTO admins (username, password_hash) VALUES (?, ?)",
                   ("admin", pw))
        db.commit()
        print("[INFO] Default admin created  ➜  username: admin  password: admin123")

# Run init_db inside app context at startup
with app.app_context():
    init_db()

# ---------------------------------------------------------------------------
# Auth decorator
# ---------------------------------------------------------------------------

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("admin_logged_in"):
            flash("Please log in to access the admin panel.", "warning")
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return decorated

# ---------------------------------------------------------------------------
# File helpers
# ---------------------------------------------------------------------------

def allowed_file(filename):
    return ("." in filename and
            filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT)

# ---------------------------------------------------------------------------
# Public routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/topics")
def topics():
    return render_template("topics.html")

@app.route("/book", methods=["GET", "POST"])
def book():
    if request.method == "POST":
        name         = request.form.get("name",         "").strip()
        phone        = request.form.get("phone",        "").strip()
        email        = request.form.get("email",        "").strip()
        city         = request.form.get("city",         "").strip()
        session_type = request.form.get("session_type", "").strip()

        errors = []
        if not name:         errors.append("Name is required.")
        if not phone:        errors.append("Phone number is required.")
        if len(phone) < 10:  errors.append("Enter a valid phone number.")
        if not email or "@" not in email:
                             errors.append("Enter a valid email address.")
        if not city:         errors.append("City is required.")
        if not session_type: errors.append("Please select a session type.")

        if errors:
            for e in errors:
                flash(e, "error")
            return render_template("book.html",
                                   form_data=request.form)

        # Store booking data in session temporarily (screenshot uploaded on next page)
        session["pending_booking"] = {
            "name":         name,
            "phone":        phone,
            "email":        email,
            "city":         city,
            "session_type": session_type,
        }
        return redirect(url_for("payment"))

    return render_template("book.html", form_data={})

@app.route("/payment", methods=["GET", "POST"])
def payment():
    pending = session.get("pending_booking")
    if not pending:
        flash("Please fill in your details first.", "warning")
        return redirect(url_for("book"))

    if request.method == "POST":
        screenshot_filename = None

        if "screenshot" in request.files:
            file = request.files["screenshot"]
            if file and file.filename and allowed_file(file.filename):
                safe_name = secure_filename(file.filename)
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_")
                screenshot_filename = timestamp + safe_name
                file.save(os.path.join(app.config["UPLOAD_FOLDER"],
                                       screenshot_filename))

        db = get_db()
        db.execute(
            """INSERT INTO bookings
               (name, phone, email, city, session_type, screenshot, status, created_at)
               VALUES (?, ?, ?, ?, ?, ?, 'pending', ?)""",
            (pending["name"], pending["phone"], pending["email"],
             pending["city"], pending["session_type"],
             screenshot_filename, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        db.commit()
        session.pop("pending_booking", None)
        flash("Booking submitted successfully! We will confirm shortly.", "success")
        return redirect(url_for("booking_confirmed"))

    return render_template("payment.html", booking=pending)

@app.route("/booking-confirmed")
def booking_confirmed():
    return render_template("booking_confirmed.html")

# ---------------------------------------------------------------------------
# Admin routes
# ---------------------------------------------------------------------------

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if session.get("admin_logged_in"):
        return redirect(url_for("admin_dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        db   = get_db()
        row  = db.execute("SELECT * FROM admins WHERE username = ?",
                          (username,)).fetchone()
        if row and check_password_hash(row["password_hash"], password):
            session["admin_logged_in"] = True
            session["admin_username"]  = username
            return redirect(url_for("admin_dashboard"))

        flash("Invalid username or password.", "error")

    return render_template("admin_login.html")

@app.route("/admin/logout")
def admin_logout():
    session.clear()
    flash("Logged out successfully.", "success")
    return redirect(url_for("admin_login"))

@app.route("/admin")
@login_required
def admin_dashboard():
    db       = get_db()
    status   = request.args.get("status", "all")
    query    = "SELECT * FROM bookings"
    params   = []
    if status in ("pending", "approved", "rejected"):
        query += " WHERE status = ?"
        params.append(status)
    query += " ORDER BY created_at DESC"
    bookings = db.execute(query, params).fetchall()

    counts = {
        "all":      db.execute("SELECT COUNT(*) FROM bookings").fetchone()[0],
        "pending":  db.execute("SELECT COUNT(*) FROM bookings WHERE status='pending'").fetchone()[0],
        "approved": db.execute("SELECT COUNT(*) FROM bookings WHERE status='approved'").fetchone()[0],
        "rejected": db.execute("SELECT COUNT(*) FROM bookings WHERE status='rejected'").fetchone()[0],
    }
    return render_template("admin.html",
                           bookings=bookings, counts=counts, current_status=status)

@app.route("/admin/booking/<int:booking_id>/action", methods=["POST"])
@login_required
def booking_action(booking_id):
    action = request.form.get("action")
    if action not in ("approve", "reject"):
        flash("Invalid action.", "error")
        return redirect(url_for("admin_dashboard"))

    new_status = "approved" if action == "approve" else "rejected"
    db = get_db()
    db.execute("UPDATE bookings SET status = ? WHERE id = ?",
               (new_status, booking_id))
    db.commit()
    flash(f"Booking #{booking_id} has been {new_status}.", "success")
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/booking/<int:booking_id>/delete", methods=["POST"])
@login_required
def delete_booking(booking_id):
    db  = get_db()
    row = db.execute("SELECT screenshot FROM bookings WHERE id = ?",
                     (booking_id,)).fetchone()
    if row and row["screenshot"]:
        path = os.path.join(app.config["UPLOAD_FOLDER"], row["screenshot"])
        if os.path.exists(path):
            os.remove(path)
    db.execute("DELETE FROM bookings WHERE id = ?", (booking_id,))
    db.commit()
    flash(f"Booking #{booking_id} deleted.", "success")
    return redirect(url_for("admin_dashboard"))

# Serve uploaded screenshots safely
@app.route("/uploads/<path:filename>")
@login_required
def uploaded_file(filename):
    from flask import send_from_directory
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

# ---------------------------------------------------------------------------
# Error handlers
# ---------------------------------------------------------------------------

@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404

@app.errorhandler(413)
def too_large(e):
    flash("File is too large. Maximum size is 5 MB.", "error")
    return redirect(request.referrer or url_for("payment"))

# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True, port=5000)
