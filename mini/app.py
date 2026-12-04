"""Object Counting System - Flask application."""
import csv
import io
import os
import uuid
import os
from functools import wraps

from flask import (Flask, Response, abort, flash, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

import database as db
import detection
import training

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "static", "uploads")
RESULT_DIR = os.path.join(BASE_DIR, "static", "results")
IMAGE_EXT = {"jpg", "jpeg", "png", "bmp", "webp"}
VIDEO_EXT = {"mp4", "avi", "mov", "mkv"}

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-secret-key-in-production")
app.config["MAX_CONTENT_LENGTH"] = 200 * 1024 * 1024   # 200 MB upload limit
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(RESULT_DIR, exist_ok=True)
TRAINING_DIR = os.path.join(BASE_DIR, "training")
os.makedirs(TRAINING_DIR, exist_ok=True)
training_manager = training.TrainingManager(TRAINING_DIR)
try:
    db.initialize()
except Exception as exc:
    app.logger.warning("Database is unavailable: %s", exc)


# ---------------- helpers ----------------
def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in first.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapper


def is_admin():
    return session.get("role") == "admin"


def save_upload(file, allowed):
    """Validate extension, save with a unique name. Returns (stored_name, path) or None."""
    if not file or not file.filename or "." not in file.filename:
        return None
    ext = file.filename.rsplit(".", 1)[-1].lower()
    if ext not in allowed:
        return None
    stored = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
    path = os.path.join(UPLOAD_DIR, stored)
    file.save(path)
    return stored, path


def get_conf(default=0.5):
    try:
        return min(max(float(request.form.get("confidence", default)), 0.05), 0.95)
    except ValueError:
        return default


def get_category():
    category = request.form.get("category", "all").strip().lower()
    allowed = {
        "all", "person", "bicycle", "car", "coin",
        *detection.FRUIT_CATEGORIES,
    }
    return category if category in allowed else "all"


@app.errorhandler(413)
def too_large(_):
    flash("File too large (max 200 MB).", "danger")
    return redirect(request.referrer or url_for("dashboard"))


# ---------------- auth ----------------
@app.route("/")
def index():
    return redirect(url_for("dashboard") if "user_id" in session else url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 6:
            flash("Fill all fields; password must be at least 6 characters.", "danger")
        elif db.get_user_by_email(email):
            flash("That email is already registered.", "danger")
        else:
            role = "admin" if db.user_count() == 0 else "user"   # first user = admin
            db.create_user(name, email, generate_password_hash(password), role)
            flash(f"Account created ({role}). Please log in.", "success")
            return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = db.get_user_by_email(email)
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session.update(user_id=user["user_id"], user_name=user["name"], role=user["role"])
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out.", "info")
    return redirect(url_for("login"))


# ---------------- pages ----------------
@app.route("/dashboard")
@login_required
def dashboard():
    stats = db.get_stats(session["user_id"], is_admin())
    recent = db.get_history(session["user_id"], is_admin())[:5]
    users = db.get_all_users() if is_admin() else []
    return render_template("dashboard.html", stats=stats, recent=recent, users=users)


@app.route("/image", methods=["GET", "POST"])
@login_required
def image_upload():
    if request.method == "POST":
        saved = save_upload(request.files.get("file"), IMAGE_EXT)
        if not saved:
            flash("Please upload a valid image (jpg, png, bmp, webp).", "danger")
            return redirect(url_for("image_upload"))
        stored, path = saved
        out_name = f"{uuid.uuid4().hex}_result.jpg"
        try:
            counts, total = detection.detect_image(
                path, os.path.join(RESULT_DIR, out_name),
                get_conf(), get_category()
            )
        except Exception as exc:
            flash(f"Detection failed: {exc}", "danger")
            return redirect(url_for("image_upload"))
        did = db.save_analysis(session["user_id"], request.files["file"].filename, "image",
                               total, f"uploads/{stored}", f"results/{out_name}", counts)
        return redirect(url_for("results", detection_id=did))
    return render_template("image_upload.html")


@app.route("/video", methods=["GET", "POST"])
@login_required
def video_upload():
    if request.method == "POST":
        saved = save_upload(request.files.get("file"), VIDEO_EXT)
        if not saved:
            flash("Please upload a valid video (mp4, avi, mov, mkv).", "danger")
            return redirect(url_for("video_upload"))
        stored, path = saved
        out_name = f"{uuid.uuid4().hex}_result.mp4"
        mode = request.form.get("mode", "unique")
        mode = mode if mode in ("unique", "line") else "unique"
        try:
            counts, total = detection.process_video(path, os.path.join(RESULT_DIR, out_name),
                                                    get_conf(), mode, category=get_category())
        except Exception as exc:
            flash(f"Video processing failed: {exc}", "danger")
            return redirect(url_for("video_upload"))
        did = db.save_analysis(session["user_id"], request.files["file"].filename, "video",
                               total, f"uploads/{stored}", f"results/{out_name}", counts)
        return redirect(url_for("results", detection_id=did))
    return render_template("video_upload.html")


@app.route("/live")
@login_required
def live():
    return render_template("live.html")


@app.route("/video_feed")
@login_required
def video_feed():
    try:
        conf = float(request.args.get("conf", 0.5))
    except ValueError:
        conf = 0.5
    conf = min(max(conf, 0.05), 0.95)
    category = request.args.get("category", "all").strip().lower()
    allowed = {
        "all", "person", "bicycle", "car", "coin",
        *detection.FRUIT_CATEGORIES,
    }
    if category not in allowed:
        category = "all"
    return Response(detection.live_frames(conf, category=category),
                    mimetype="multipart/x-mixed-replace; boundary=frame")


@app.route("/results/<int:detection_id>")
@login_required
def results(detection_id):
    head, details = db.get_analysis(detection_id)
    if not head or (head["user_id"] != session["user_id"] and not is_admin()):
        abort(404)
    return render_template("results.html", head=head, details=details)


@app.route("/history")
@login_required
def history():
    q = request.args.get("q", "").strip()
    rows = db.get_history(session["user_id"], is_admin(), q)
    return render_template("history.html", rows=rows, q=q)


@app.route("/reports")
@login_required
def reports():
    return render_template("reports.html", stats=db.get_stats(session["user_id"], is_admin()))


@app.route("/reports/export")
@login_required
def export_csv():
    rows = db.get_history(session["user_id"], is_admin())
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["ID", "User", "File", "Type", "Total", "Breakdown", "Date"])
    for r in rows:
        _, details = db.get_analysis(r["detection_id"])
        breakdown = "; ".join(f"{d['object_name']}={d['object_count']}" for d in details)
        writer.writerow([r["detection_id"], r["user_name"], r["file_name"], r["input_type"],
                         r["total_count"], breakdown, r["created_at"]])
    return Response(buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=object_counts.csv"})


@app.route("/training", methods=["GET", "POST"])
@login_required
def model_training():
    if not is_admin():
        abort(403)
    if request.method == "POST":
        dataset = request.files.get("dataset")
        if not dataset or not dataset.filename.lower().endswith(".zip"):
            flash("Upload a ZIP dataset.", "danger")
            return redirect(url_for("model_training"))
        zip_name = f"{uuid.uuid4().hex}_dataset.zip"
        zip_path = os.path.join(TRAINING_DIR, zip_name)
        dataset.save(zip_path)
        try:
            epochs = min(max(int(request.form.get("epochs", "30")), 5), 300)
            image_size = int(request.form.get("image_size", "640"))
            if image_size not in (320, 416, 640, 1280):
                image_size = 640
        except (TypeError, ValueError):
            flash("Invalid training settings.", "danger")
            return redirect(url_for("model_training"))
        if not training_manager.start(zip_path, epochs, image_size):
            flash("Training is already running.", "warning")
        else:
            flash("Custom model training started.", "success")
        return redirect(url_for("model_training"))
    status = training_manager.get_status()
    if status["state"] == "complete":
        detection.reload_model()
    return render_template("training.html", status=status)


@app.route("/training/status")
@login_required
def training_status():
    if not is_admin():
        abort(403)
    status = training_manager.get_status()
    if status["state"] == "complete":
        detection.reload_model()
    return status


if __name__ == "__main__":
    app.run(debug=True, threaded=True)
