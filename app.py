import os
import sqlite3
from functools import wraps
from pathlib import Path

from dotenv import load_dotenv
from flask import (
    Flask,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "instance" / "datasecure.db"

load_dotenv(BASE_DIR / ".env")

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "change-me-in-production")
app.config["DATABASE"] = str(DB_PATH)


def get_db():
    if "db" not in g:
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            full_name TEXT NOT NULL,
            department TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('admin', 'worker')),
            password_hash TEXT NOT NULL,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    db.commit()
    seed_demo_users()
    
    # Create activities table
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            user_id INTEGER,
            activity_type TEXT CHECK(activity_type IN ('task', 'event', 'log')),
            status TEXT CHECK(status IN ('pending', 'completed')),
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
        """
    )
    db.commit()
    
    # Seed sample activities
    activities_count = db.execute(
        "SELECT COUNT(*) AS total FROM activities"
    ).fetchone()["total"]
    
    if activities_count == 0:
        sample_activities = [
            {
                "title": "Staff Training Session",
                "description": "Upcoming training on new software tools for all departments.",
                "user_id": 1,
                "activity_type": "event",
                "status": "pending",
            },
            {
                "title": "System Security Audit",
                "description": "Conduct quarterly security audit on all systems.",
                "user_id": 2,
                "activity_type": "task",
                "status": "pending",
            },
            {
                "title": "Company Policy Review",
                "description": "Annual policy documents have been reviewed and updated.",
                "user_id": 1,
                "activity_type": "log",
                "status": "completed",
            },
        ]
        for activity in sample_activities:
            db.execute(
                """
                INSERT INTO activities 
                (title, description, user_id, activity_type, status)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    activity["title"],
                    activity["description"],
                    activity["user_id"],
                    activity["activity_type"],
                    activity["status"],
                ),
            )
        db.commit()


def seed_demo_users():
    db = get_db()
    users = db.execute("SELECT COUNT(*) AS total FROM users").fetchone()["total"]
    if users == 0:
        demo_users = [
            {
                "username": "admin",
                "email": "admin@ttsetglobal.local",
                "full_name": "TTSET System Administrator",
                "department": "Administration",
                "role": "admin",
                "password": "Admin@12345",
            },
            {
                "username": "worker",
                "email": "worker@ttsetglobal.local",
                "full_name": "TTSET Staff Member",
                "department": "ICT Support",
                "role": "worker",
                "password": "Worker@12345",
            },
        ]
        for user in demo_users:
            db.execute(
                """
                INSERT INTO users (username, email, full_name, department, role, password_hash)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    user["username"],
                    user["email"],
                    user["full_name"],
                    user["department"],
                    user["role"],
                    generate_password_hash(user["password"]),
                ),
            )
        db.commit()


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped_view


def role_required(*allowed_roles):
    def decorator(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            if "user_id" not in session:
                flash("Please log in to continue.", "warning")
                return redirect(url_for("login"))
            if session.get("role") not in allowed_roles:
                flash("You do not have permission to access that page.", "danger")
                return redirect(url_for("dashboard"))
            return view(*args, **kwargs)

        return wrapped_view

    return decorator


@app.before_request
def load_logged_in_user():
    g.user = None
    user_id = session.get("user_id")
    if user_id:
        g.user = (
            get_db()
            .execute("SELECT * FROM users WHERE id = ?", (user_id,))
            .fetchone()
        )


@app.route("/")
def index():
    if g.user:
        return redirect(url_for("dashboard"))
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    """
    For TTSET GLOBAL LTD demo purposes, registration creates worker accounts only.
    Admin accounts should be created by the system owner.
    """
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        username = request.form.get("username", "").strip().lower()
        email = request.form.get("email", "").strip().lower()
        department = request.form.get("department", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        error = None
        if not all([full_name, username, email, department, password, confirm_password]):
            error = "All fields are required."
        elif len(password) < 8:
            error = "Password must be at least 8 characters long."
        elif password != confirm_password:
            error = "Passwords do not match."

        db = get_db()
        existing_user = db.execute(
            "SELECT id FROM users WHERE username = ? OR email = ?",
            (username, email),
        ).fetchone()
        if not error and existing_user:
            error = "Username or email already exists."

        if error:
            flash(error, "danger")
            return render_template("register.html")

        db.execute(
            """
            INSERT INTO users (username, email, full_name, department, role, password_hash)
            VALUES (?, ?, ?, ?, 'worker', ?)
            """,
            (username, email, full_name, department, generate_password_hash(password)),
        )
        db.commit()
        flash("Staff account created successfully. You can now log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")

        user = get_db().execute(
            "SELECT * FROM users WHERE username = ?",
            (username,),
        ).fetchone()

        if not user or not check_password_hash(user["password_hash"], password):
            flash("Invalid username or password.", "danger")
            return render_template("login.html")

        session.clear()
        session["user_id"] = user["id"]
        session["role"] = user["role"]
        session["username"] = user["username"]

        flash(f"Welcome back, {user['full_name']}!", "success")
        return redirect(url_for("dashboard"))

    return render_template("login.html")


@app.route("/dashboard")
@login_required
def dashboard():
    if session.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))
    return redirect(url_for("worker_dashboard"))


@app.route("/admin/dashboard")
@role_required("admin")
def admin_dashboard():
    db = get_db()

    q = request.args.get("q", "").strip()
    if q:
        users = db.execute(
            """
            SELECT id, username, email, full_name, department, role
            FROM users
            WHERE full_name LIKE ? OR username LIKE ? OR email LIKE ? OR department LIKE ?
            ORDER BY role ASC, username ASC
            """,
            (f"%{q}%", f"%{q}%", f"%{q}%", f"%{q}%"),
        ).fetchall()
    else:
        users = db.execute(
            """
            SELECT id, username, email, full_name, department, role
            FROM users
            ORDER BY role ASC, username ASC
            """
        ).fetchall()

    total_users = db.execute(
        "SELECT COUNT(*) AS total FROM users"
    ).fetchone()["total"]

    total_workers = db.execute(
        "SELECT COUNT(*) AS total FROM users WHERE role = 'worker'"
    ).fetchone()["total"]

    total_admins = db.execute(
        "SELECT COUNT(*) AS total FROM users WHERE role = 'admin'"
    ).fetchone()["total"]

    latest_user = db.execute(
        """
        SELECT id, username, full_name, department, role
        FROM users
        ORDER BY id DESC
        LIMIT 1
        """
    ).fetchone()

    activities = get_activities()[:5]
    return render_template(
        "admin_dashboard.html",
        users=users,
        total_users=total_users,
        total_workers=total_workers,
        total_admins=total_admins,
        latest_user=latest_user,
        q=q,
        activities=activities,
    )


# Admin Staff Management Routes
@app.route("/admin/staff/<int:user_id>/edit", methods=["GET", "POST"])
@role_required("admin")
def edit_staff(user_id):
    db = get_db()
    user = db.execute(
        "SELECT * FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    
    if not user:
        flash("Staff member not found.", "danger")
        return redirect(url_for("admin_dashboard"))
    
    if user["id"] == g.user["id"]:
        flash("You cannot edit your own account.", "danger")
        return redirect(url_for("admin_dashboard"))
    
    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        email = request.form.get("email", "").strip().lower()
        full_name = request.form.get("full_name", "").strip()
        department = request.form.get("department", "").strip()
        role = request.form.get("role", "")
        
        error = None
        if not all([username, email, full_name, department, role]):
            error = "All fields are required."
        elif role not in ["admin", "worker"]:
            error = "Invalid role selected."
        
        existing_user = db.execute(
            "SELECT id FROM users WHERE (username = ? OR email = ?) AND id != ?",
            (username, email, user_id),
        ).fetchone()
        if existing_user:
            error = "Username or email already taken by another user."
        
        if error:
            flash(error, "danger")
        else:
            db.execute(
                """
                UPDATE users 
                SET username = ?, email = ?, full_name = ?, department = ?, role = ?, updated_at = DATETIME('now')
                WHERE id = ?
                """,
                (username, email, full_name, department, role, user_id),
            )
            db.commit()
            flash(f"Staff member {full_name} updated successfully.", "success")
            return redirect(url_for("admin_dashboard"))
    
    return render_template("admin_edit_staff.html", user=user)


@app.route("/admin/staff/<int:user_id>/delete", methods=["GET", "POST"])
@role_required("admin")
def delete_staff(user_id):
    db = get_db()
    user = db.execute(
        "SELECT * FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    
    if not user:
        flash("Staff member not found.", "danger")
        return redirect(url_for("admin_dashboard"))
    
    if user["id"] == g.user["id"]:
        flash("You cannot delete your own account.", "danger")
        return redirect(url_for("admin_dashboard"))
    
    if request.method == "POST":
        # Delete associated activities first
        db.execute("DELETE FROM activities WHERE user_id = ?", (user_id,))
        db.execute("DELETE FROM users WHERE id = ?", (user_id,))
        db.commit()
        flash(f"Staff member {user['full_name']} has been deleted.", "success")
        return redirect(url_for("admin_dashboard"))
    
    return render_template("confirm_delete.html", user=user)


@app.route("/admin/staff/<int:user_id>/toggle-role", methods=["POST"])
@role_required("admin")
def toggle_staff_role(user_id):
    db = get_db()
    user = db.execute(
        "SELECT id, full_name, role FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    
    if not user:
        flash("Staff member not found.", "danger")
        return redirect(url_for("admin_dashboard"))
    
    if user["id"] == g.user["id"]:
        flash("You cannot change your own role.", "danger")
        return redirect(url_for("admin_dashboard"))
    
    new_role = "worker" if user["role"] == "admin" else "admin"
    db.execute(
        "UPDATE users SET role = ?, updated_at = DATETIME('now') WHERE id = ?",
        (new_role, user_id),
    )
    db.commit()
    flash(f"{user['full_name']}'s role changed to {new_role.title()}.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/worker/dashboard")\n@role_required("worker")\ndef worker_dashboard():
        activities = get_activities()[:5]
        return render_template(
            "worker_dashboard.html",
            user=g.user,
            activities=activities,
        )


def get_activities():
    db = get_db()
    if session.get("role") == "admin":
        activities = db.execute(
            """
            SELECT a.*, u.full_name as assigned_name
            FROM activities a 
            LEFT JOIN users u ON a.user_id = u.id 
            ORDER BY a.created_at DESC
            """
        ).fetchall()
    else:
        viewer_id = session["user_id"]
        activities = db.execute(
            """
            SELECT a.*, u.full_name as assigned_name
            FROM activities a 
            LEFT JOIN users u ON a.user_id = u.id 
            WHERE a.user_id = ?
            ORDER BY a.created_at DESC
            """, 
            (viewer_id,)
        ).fetchall()
    return activities


@app.route("/activities")
@login_required
def list_activities():
    activities = get_activities()
    return render_template("activities.html", activities=activities)


@app.route("/activities/add", methods=["GET", "POST"])
@login_required
def add_activity():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        activity_type = request.form.get("activity_type", "")
        
        if title and activity_type in ("task", "event", "log"):
            db = get_db()
            db.execute(
                """
                INSERT INTO activities (title, description, user_id, activity_type, status)
                VALUES (?, ?, ?, ?, 'pending')
                """,
                (title, description, g.user["id"], activity_type)
            )
            db.commit()
            flash("Activity created successfully!", "success")
            return redirect(url_for("list_activities"))
        else:
            flash("Title and type are required.", "danger")
    
    return render_template("add_activity.html")


@app.route("/activities/<int:activity_id>/complete", methods=["POST"])
@login_required
def complete_activity(activity_id):
    db = get_db()
    activity = db.execute(
        "SELECT * FROM activities WHERE id = ?",
        (activity_id,)
    ).fetchone()
    
    if not activity:
        flash("Activity not found.", "danger")
        return redirect(url_for("list_activities"))
    
    if activity["status"] == "completed" or (session.get("role") != "admin" and activity["user_id"] != g.user["id"]):
        flash("You cannot complete this activity.", "danger")
        return redirect(url_for("list_activities"))
    
    new_status = "completed" if activity["status"] == "pending" else "pending"
    db.execute(
        "UPDATE activities SET status = ? WHERE id = ?",
        (new_status, activity_id)
    )
    db.commit()
    flash("Activity status updated!", "success")
    return redirect(url_for("list_activities"))


@app.route("/worker/profile")
@role_required("worker")
def worker_profile():
    return render_template("worker_profile.html", user=g.user)


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for("login"))


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    with app.app_context():
        init_db()
    app.run(debug=True)
