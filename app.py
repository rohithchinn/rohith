from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, jsonify
)
from database import (
    init_db, get_connection, get_all_visitors,
    get_visitor, current_time
)
from functools import wraps
import qrcode
import os
import uuid
import base64
from io import BytesIO
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "change-this-secret-key")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
QR_FOLDER = os.path.join(BASE_DIR, "static", "qrcodes")
os.makedirs(QR_FOLDER, exist_ok=True)
init_db()


def login_required(route):
    @wraps(route)
    def wrapper(*args, **kwargs):
        if "admin" not in session:
            return redirect(url_for("login"))
        return route(*args, **kwargs)
    return wrapper


@app.route("/")
def home():
    return redirect(url_for("dashboard" if "admin" in session else "login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        conn = get_connection()
        admin = conn.execute(
            "SELECT * FROM admins WHERE username=?",
            (username,)
        ).fetchone()
        conn.close()
        password_valid = False
        if admin:
            stored_password = admin["password"]
            password_valid = check_password_hash(stored_password, password)
            if not password_valid and stored_password == password:
                password_valid = True
                conn = get_connection()
                conn.execute(
                    "UPDATE admins SET password=? WHERE username=?",
                    (generate_password_hash(password), username)
                )
                conn.commit()
                conn.close()
        if password_valid:
            session.clear()
            session["admin"] = username
            return redirect(url_for("dashboard"))
        flash("Invalid username or password")
    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_connection()
    total = conn.execute("SELECT COUNT(*) FROM visitors").fetchone()[0]
    inside = conn.execute(
        "SELECT COUNT(*) FROM visitors WHERE status='Inside'"
    ).fetchone()[0]
    exited = conn.execute(
        "SELECT COUNT(*) FROM visitors WHERE status='Exited'"
    ).fetchone()[0]
    pending = conn.execute(
        "SELECT COUNT(*) FROM visitors WHERE status='Pending'"
    ).fetchone()[0]
    recent = conn.execute(
        "SELECT * FROM visitors ORDER BY id DESC LIMIT 5"
    ).fetchall()
    conn.close()
    return render_template(
        "dashboard.html", total=total, inside=inside,
        exited=exited, pending=pending, recent=recent
    )


@app.route("/register", methods=["GET", "POST"])
@login_required
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        purpose = request.form.get("purpose", "").strip()
        person = request.form.get("person_to_meet", "").strip()

        if not all([name, phone, purpose, person]):
            flash("Please fill all required fields")
            return redirect(url_for("register"))
        if not phone.isdigit() or len(phone) != 10:
            flash("Enter a valid 10-digit phone number")
            return redirect(url_for("register"))

        pass_id = "GP-" + uuid.uuid4().hex[:8].upper()
        conn = get_connection()
        conn.execute("""
            INSERT INTO visitors
            (pass_id, name, phone, email, purpose, person_to_meet)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (pass_id, name, phone, email, purpose, person))
        conn.commit()
        conn.close()

        qr = qrcode.make(pass_id)
        qr.save(os.path.join(QR_FOLDER, pass_id + ".png"))
        return redirect(url_for("gatepass", pass_id=pass_id))

    return render_template("visitor_register.html")


@app.route("/gatepass/<pass_id>")
@login_required
def gatepass(pass_id):
    visitor = get_visitor(pass_id)
    if not visitor:
        return "Visitor not found", 404

    qr_path = os.path.join(QR_FOLDER, pass_id + ".png")
    if not os.path.isfile(qr_path):
        qrcode.make(pass_id).save(qr_path)

    qr_buffer = BytesIO()
    qrcode.make(pass_id).save(qr_buffer, format="PNG")
    qr_data_uri = "data:image/png;base64," + base64.b64encode(
        qr_buffer.getvalue()
    ).decode("ascii")

    return render_template(
        "gatepass.html", visitor=visitor, qr_data_uri=qr_data_uri
    )


@app.route("/scanner")
@login_required
def scanner():
    return render_template("scanner.html")


@app.route("/verify", methods=["POST"])
@login_required
def verify():
    data = request.get_json(silent=True) or {}
    pass_id = str(data.get("pass_id", "")).strip()
    if not pass_id:
        return jsonify(success=False, message="Invalid QR code")

    visitor = get_visitor(pass_id)
    if not visitor:
        return jsonify(success=False, message="Visitor not found")
    if visitor["status"] == "Exited":
        return jsonify(success=False, message="Visitor has already exited")
    if visitor["status"] not in ("Pending", "Inside"):
        return jsonify(success=False, message="Invalid visitor status")

    action = "entry" if visitor["status"] == "Pending" else "exit"
    message = (
        "Visitor verified. Confirm entry."
        if action == "entry"
        else "Visitor is inside. Confirm exit."
    )
    return jsonify(
        success=True, message=message,
        visitor=dict(visitor), action=action
    )


@app.route("/update_status", methods=["POST"])
@login_required
def update_status():
    data = request.get_json(silent=True) or {}
    pass_id = str(data.get("pass_id", "")).strip()
    action = data.get("action")
    visitor = get_visitor(pass_id)
    if not visitor:
        return jsonify(success=False, message="Visitor not found")

    conn = get_connection()
    if action == "entry" and visitor["status"] == "Pending":
        cursor = conn.execute(
            "UPDATE visitors SET status='Inside', entry_time=? "
            "WHERE pass_id=? AND status='Pending'",
            (current_time(), pass_id)
        )
        if cursor.rowcount != 1:
            conn.close()
            return jsonify(success=False, message="Visitor status changed. Please scan again")
        message = "Visitor entry recorded successfully"
    elif action == "exit" and visitor["status"] == "Inside":
        cursor = conn.execute(
            "UPDATE visitors SET status='Exited', exit_time=? "
            "WHERE pass_id=? AND status='Inside'",
            (current_time(), pass_id)
        )
        if cursor.rowcount != 1:
            conn.close()
            return jsonify(success=False, message="Visitor status changed. Please scan again")
        message = "Visitor exit recorded successfully"
    else:
        conn.close()
        return jsonify(success=False, message="Invalid or completed action")

    conn.commit()
    conn.close()
    return jsonify(success=True, message=message)


@app.route("/history")
@login_required
def history():
    return render_template("visitor_history.html", visitors=get_all_visitors())


@app.route("/reports")
@login_required
def reports():
    conn = get_connection()
    total = conn.execute("SELECT COUNT(*) FROM visitors").fetchone()[0]
    inside = conn.execute(
        "SELECT COUNT(*) FROM visitors WHERE status='Inside'"
    ).fetchone()[0]
    exited = conn.execute(
        "SELECT COUNT(*) FROM visitors WHERE status='Exited'"
    ).fetchone()[0]
    pending = conn.execute(
        "SELECT COUNT(*) FROM visitors WHERE status='Pending'"
    ).fetchone()[0]
    conn.close()
    return render_template(
        "reports.html", total=total, inside=inside,
        exited=exited, pending=pending
    )


if __name__ == "__main__":
    app.run(debug=True)
