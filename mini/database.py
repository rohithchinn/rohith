"""MySQL access layer. Credentials come from environment variables
(defaults suit a fresh XAMPP install: user=root, empty password)."""
import os
import mysql.connector

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "object_counting"),
}


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def initialize():
    """Create the database and tables when they do not exist yet."""
    config = dict(DB_CONFIG)
    database = config.pop("database")
    conn = mysql.connector.connect(**config)
    try:
        cur = conn.cursor()
        cur.execute(
            "CREATE DATABASE IF NOT EXISTS "
            f"`{database.replace('`', '``')}` "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        cur.execute(f"USE `{database.replace('`', '``')}`")
        cur.execute(
            "CREATE TABLE IF NOT EXISTS users ("
            "user_id INT AUTO_INCREMENT PRIMARY KEY,"
            "name VARCHAR(100) NOT NULL,"
            "email VARCHAR(150) NOT NULL UNIQUE,"
            "password_hash VARCHAR(255) NOT NULL,"
            "role ENUM('admin','user') NOT NULL DEFAULT 'user',"
            "created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP)")
        cur.execute(
            "CREATE TABLE IF NOT EXISTS detection_history ("
            "detection_id INT AUTO_INCREMENT PRIMARY KEY,"
            "user_id INT NOT NULL,"
            "file_name VARCHAR(255) NOT NULL,"
            "input_type ENUM('image','video') NOT NULL,"
            "total_count INT NOT NULL DEFAULT 0,"
            "input_path VARCHAR(255),"
            "output_path VARCHAR(255),"
            "created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,"
            "INDEX idx_history_user (user_id),"
            "CONSTRAINT fk_history_user FOREIGN KEY (user_id) "
            "REFERENCES users(user_id) ON DELETE CASCADE)")
        cur.execute(
            "CREATE TABLE IF NOT EXISTS object_details ("
            "detail_id INT AUTO_INCREMENT PRIMARY KEY,"
            "detection_id INT NOT NULL,"
            "object_name VARCHAR(100) NOT NULL,"
            "object_count INT NOT NULL,"
            "INDEX idx_detail_detection (detection_id),"
            "CONSTRAINT fk_detail_detection FOREIGN KEY (detection_id) "
            "REFERENCES detection_history(detection_id) ON DELETE CASCADE)")
        conn.commit()
        cur.close()
    finally:
        conn.close()


def _run(sql, params=(), fetch=None, commit=False):
    """Run one parameterised query. fetch = 'one' | 'all' | None."""
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params)
        result = None
        if fetch == "one":
            result = cur.fetchone()
        elif fetch == "all":
            result = cur.fetchall()
        if commit:
            conn.commit()
            if fetch is None:
                result = cur.lastrowid
        cur.close()
        return result
    finally:
        conn.close()


# ---------------- users ----------------
def user_count():
    return _run("SELECT COUNT(*) AS c FROM users", fetch="one")["c"]


def create_user(name, email, password_hash, role="user"):
    return _run(
        "INSERT INTO users (name, email, password_hash, role) VALUES (%s,%s,%s,%s)",
        (name, email, password_hash, role), commit=True)


def get_user_by_email(email):
    return _run("SELECT * FROM users WHERE email=%s", (email,), fetch="one")


def get_all_users():
    return _run("SELECT user_id, name, email, role, created_at FROM users ORDER BY created_at DESC",
                fetch="all")


# ---------------- analyses ----------------
def save_analysis(user_id, file_name, input_type, total, input_path, output_path, counts):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO detection_history "
            "(user_id, file_name, input_type, total_count, input_path, output_path) "
            "VALUES (%s,%s,%s,%s,%s,%s)",
            (user_id, file_name, input_type, total, input_path, output_path))
        detection_id = cur.lastrowid
        for name, n in counts.items():
            cur.execute(
                "INSERT INTO object_details (detection_id, object_name, object_count) VALUES (%s,%s,%s)",
                (detection_id, name, n))
        conn.commit()
        return detection_id
    finally:
        conn.close()


def get_history(user_id, is_admin=False, search=""):
    sql = ("SELECT h.*, u.name AS user_name FROM detection_history h "
           "JOIN users u ON u.user_id = h.user_id WHERE 1=1 ")
    params = []
    if not is_admin:
        sql += "AND h.user_id=%s "
        params.append(user_id)
    if search:
        sql += "AND h.file_name LIKE %s "
        params.append(f"%{search}%")
    sql += "ORDER BY h.created_at DESC"
    return _run(sql, tuple(params), fetch="all")


def get_analysis(detection_id):
    head = _run("SELECT h.*, u.name AS user_name FROM detection_history h "
                "JOIN users u ON u.user_id=h.user_id WHERE h.detection_id=%s",
                (detection_id,), fetch="one")
    if not head:
        return None, []
    details = _run("SELECT object_name, object_count FROM object_details "
                   "WHERE detection_id=%s ORDER BY object_count DESC",
                   (detection_id,), fetch="all")
    return head, details


def get_stats(user_id, is_admin=False):
    where, params = ("", ()) if is_admin else ("WHERE user_id=%s", (user_id,))
    row = _run(f"SELECT COUNT(*) AS analyses, COALESCE(SUM(total_count),0) AS objects "
               f"FROM detection_history {where}", params, fetch="one")
    top_sql = ("SELECT d.object_name, SUM(d.object_count) AS n FROM object_details d "
               "JOIN detection_history h ON h.detection_id=d.detection_id "
               + ("" if is_admin else "WHERE h.user_id=%s ")
               + "GROUP BY d.object_name ORDER BY n DESC LIMIT 5")
    row["top"] = _run(top_sql, params, fetch="all")
    return row
