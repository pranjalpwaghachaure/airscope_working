from flask import Flask, jsonify, request, send_from_directory, Response, session, redirect, url_for
from pathlib import Path
from functools import wraps
import sqlite3
import os
import re
from werkzeug.security import generate_password_hash, check_password_hash
import pandas as pd
import io
import csv
from database import initialize, replace_records, get_records, add_record, update_record, delete_record, log_activity, get_activity, DB_PATH

BASE_DIR = Path(__file__).resolve().parent
DATA_CANDIDATES = [
    BASE_DIR / "urban_air_quality_noise.csv",
    BASE_DIR / "urban_air_quality_noise_clean.csv",
]
app = Flask(__name__, static_folder="static", static_url_path="/static")
app.config["MAX_CONTENT_LENGTH"] = 200 * 1024 * 1024
app.config["SECRET_KEY"] = os.environ.get("AIRScope_SECRET_KEY", "dev-only-change-this-secret-key")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


def auth_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_auth():
    with auth_db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M:%S','now','localtime'))
        )""")


def login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            if request.path.startswith("/api/"):
                return jsonify({"error": "Please log in to continue.", "login_required": True}), 401
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapped


def read_dataset(file_obj=None):
    if file_obj is not None:
        df = pd.read_csv(file_obj)
        source = "Uploaded CSV"
    else:
        path = next((p for p in DATA_CANDIDATES if p.exists()), None)
        if path is None:
            return None, "No dataset found"
        df = pd.read_csv(path)
        source = path.name
    df.columns = [str(c).strip() for c in df.columns]
    if "City" not in df.columns:
        raise ValueError("CSV must contain a 'City' column.")
    date_col = next((c for c in ["Datetime", "Date", "datetime", "date"] if c in df.columns), None)
    if not date_col:
        raise ValueError("CSV must contain a 'Date' or 'Datetime' column.")
    df["_AirScopeDate"] = pd.to_datetime(df[date_col], errors="coerce")
    if df["_AirScopeDate"].isna().all():
        raise ValueError("No valid dates were found in the Date/Datetime column.")
    if "Hour" not in df.columns:
        df["Hour"] = df["_AirScopeDate"].dt.hour.fillna(0).astype(int)
    else:
        df["Hour"] = pd.to_numeric(df["Hour"], errors="coerce").fillna(df["_AirScopeDate"].dt.hour).fillna(0)
    metrics = [c for c in ["PM2.5", "PM10", "NO2", "CO", "O3", "Noise_dB", "Stress_Index"] if c in df.columns]
    for c in metrics:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    if not metrics:
        raise ValueError("No supported numeric metric columns found (PM2.5, PM10, NO2, CO, O3, Noise_dB, Stress_Index).")
    return (df, source, metrics), None

@app.get("/")
def index():
    return redirect(url_for("dashboard" if session.get("user_id") else "login"))


@app.get("/login")
def login():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    return send_from_directory(BASE_DIR / "static", "auth.html")


@app.get("/signup")
def signup_page():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    return send_from_directory(BASE_DIR / "static", "auth.html")


@app.get("/dashboard")
@login_required
def dashboard():
    return send_from_directory(BASE_DIR / "static", "index.html")


@app.post("/api/auth/signup")
def api_signup():
    payload = request.get_json(silent=True) or {}
    name = str(payload.get("name", "")).strip()
    email = str(payload.get("email", "")).strip().lower()
    password = str(payload.get("password", ""))
    if len(name) < 2:
        return jsonify({"error": "Enter your name (at least 2 characters)."}), 400
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return jsonify({"error": "Enter a valid email address."}), 400
    if len(password) < 8:
        return jsonify({"error": "Password must contain at least 8 characters."}), 400
    try:
        with auth_db() as conn:
            cur = conn.execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)",
                               (name, email, generate_password_hash(password)))
            user_id = cur.lastrowid
        session.clear()
        session["user_id"] = user_id
        session["user_name"] = name
        session["user_email"] = email
        return jsonify({"message": "Account created successfully.", "redirect": "/dashboard"}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "An account with this email already exists. Please log in."}), 409


@app.post("/api/auth/login")
def api_login():
    payload = request.get_json(silent=True) or {}
    email = str(payload.get("email", "")).strip().lower()
    password = str(payload.get("password", ""))
    with auth_db() as conn:
        user = conn.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Incorrect email or password."}), 401
    session.clear()
    session["user_id"] = user["id"]
    session["user_name"] = user["name"]
    session["user_email"] = user["email"]
    return jsonify({"message": "Logged in successfully.", "redirect": "/dashboard"})


@app.post("/api/auth/logout")
def api_logout():
    session.clear()
    return jsonify({"message": "Logged out.", "redirect": "/login"})


@app.get("/api/auth/me")
def api_me():
    if not session.get("user_id"):
        return jsonify({"authenticated": False}), 401
    return jsonify({"authenticated": True, "name": session.get("user_name"), "email": session.get("user_email")})

@app.get("/api/data")
@login_required
def api_data():
    try:
        records, source = get_records()
        if not records:
            result, error = read_dataset()
            if error:
                return jsonify({"error": error, "demo": True}), 404
            df, source, metrics = result
            out = df.drop(columns=["_AirScopeDate"]).copy()
            out = out.astype(object).where(pd.notna(out), None)
            records = out.to_dict(orient="records")
            replace_records(records, source)
        df = pd.DataFrame(records)
        df.columns = [str(c).strip() for c in df.columns]
        date_col = next((c for c in ["Datetime", "Date", "datetime", "date"] if c in df.columns), None)
        if not date_col:
            return jsonify({"error": "Database records need a Date or Datetime column."}), 400
        df["_AirScopeDate"] = pd.to_datetime(df[date_col], errors="coerce")
        metrics = [c for c in ["PM2.5", "PM10", "NO2", "CO", "O3", "Noise_dB", "Stress_Index"] if c in df.columns and pd.to_numeric(df[c], errors="coerce").notna().any()]
        out = df.drop(columns=["_AirScopeDate"]).copy().astype(object).where(pd.notna(df.drop(columns=["_AirScopeDate"])), None)
        dates = df["_AirScopeDate"].dt.strftime("%Y-%m-%d").dropna()
        return jsonify({
            "rows": out.to_dict(orient="records"), "source": f"{source} · SQLite",
            "metrics": metrics,
            "cities": sorted(df["City"].dropna().astype(str).unique().tolist()) if "City" in df.columns else [],
            "dateMin": dates.min() if len(dates) else "",
            "dateMax": dates.max() if len(dates) else "",
            "dateColumn": date_col,
            "database": "SQLite", "databasePath": DB_PATH.name
        })
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400

@app.post("/api/upload")
@login_required
def api_upload():
    if "file" not in request.files:
        return jsonify({"error": "Choose a CSV file first."}), 400
    f = request.files["file"]
    if not f.filename.lower().endswith(".csv"):
        return jsonify({"error": "Please upload a .csv file."}), 400
    try:
        result, error = read_dataset(f)
        if error:
            return jsonify({"error": error}), 400
        df, source, metrics = result
        # Persist the uploaded records in SQLite and retain a CSV backup.
        df_out = df.drop(columns=["_AirScopeDate"]).copy()
        df_out = df_out.astype(object).where(pd.notna(df_out), None)
        records = df_out.to_dict(orient="records")
        replace_records(records, f.filename)
        log_activity("CSV IMPORT", None, f"Replaced database records with {len(records)} rows from {f.filename}")
        f.stream.seek(0)
        target = BASE_DIR / "urban_air_quality_noise.csv"
        f.save(target)
        return api_data()
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


@app.post("/api/records")
@login_required
def api_add_record():
    payload = request.get_json(silent=True) or {}
    if not isinstance(payload, dict) or not payload:
        return jsonify({"error": "A non-empty record is required."}), 400
    if not payload.get("City"):
        return jsonify({"error": "City is required."}), 400
    if not any(payload.get(k) for k in ("Date", "Datetime", "date", "datetime")):
        return jsonify({"error": "Date or Datetime is required."}), 400
    try:
        record_id = add_record(payload)
        log_activity("ADD", record_id, f"Added record for city {payload.get('City', 'Unknown')}")
        return jsonify({"message": "Record added to SQLite.", "id": record_id, "data": api_data().get_json()}), 201
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400

@app.put("/api/records/<int:record_id>")
@login_required
def api_update_record(record_id):
    payload = request.get_json(silent=True) or {}
    if not isinstance(payload, dict) or not payload:
        return jsonify({"error": "Updated record data is required."}), 400
    if not payload.get("City"):
        return jsonify({"error": "City is required."}), 400
    if not any(payload.get(k) for k in ("Date", "Datetime", "date", "datetime")):
        return jsonify({"error": "Date or Datetime is required."}), 400
    try:
        if not update_record(record_id, payload):
            return jsonify({"error": "Record not found."}), 404
        log_activity("UPDATE", record_id, f"Updated record for city {payload.get('City', 'Unknown')}")
        return jsonify({"message": "Record updated in SQLite.", "data": api_data().get_json()})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400

@app.delete("/api/records/<int:record_id>")
@login_required
def api_delete_record(record_id):
    try:
        if not delete_record(record_id):
            return jsonify({"error": "Record not found."}), 404
        log_activity("DELETE", record_id, "Deleted database record")
        return jsonify({"message": "Record deleted from SQLite.", "data": api_data().get_json()})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400

@app.get("/api/activity")
@login_required
def api_activity():
    try:
        return jsonify({"events": get_activity(100), "database": DB_PATH.name})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400

@app.post("/api/export")
@login_required
def api_export():
    payload = request.get_json(silent=True) or {}
    rows = payload.get("rows", [])
    filename = "airscope_filtered_data.csv"
    if not isinstance(rows, list) or not rows:
        return jsonify({"error": "No rows to export."}), 400
    stream = io.StringIO()
    cols = list(dict.fromkeys(k for row in rows if isinstance(row, dict) for k in row.keys()))
    writer = csv.DictWriter(stream, fieldnames=cols, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    return Response(stream.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename={filename}"})

if __name__ == "__main__":
    initialize()
    initialize_auth()
    app.run(host="127.0.0.1", port=5000, debug=True)
