import os
import sqlite3
from datetime import date, timedelta
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, g
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE = os.environ.get("DATABASE_PATH", os.path.join(BASE_DIR, "kaplumbik.db"))

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-change-this-before-deploying"),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "0") == "1",
)

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db

@app.teardown_appcontext
def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def init_db():
    db = get_db()
    db.executescript("""
    CREATE TABLE IF NOT EXISTS members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        display_name TEXT NOT NULL,
        created_at TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS checkins (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        member_id INTEGER NOT NULL REFERENCES members(id) ON DELETE CASCADE,
        checkin_date TEXT NOT NULL,
        UNIQUE(member_id, checkin_date)
    );
    CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        event_date TEXT NOT NULL,
        description TEXT DEFAULT '',
        created_at TEXT NOT NULL
    );
    """)
    db.commit()

with app.app_context():
    init_db()

def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped

def current_streak(member_id):
    rows = get_db().execute(
        "SELECT checkin_date FROM checkins WHERE member_id=? ORDER BY checkin_date DESC",
        (member_id,)
    ).fetchall()
    dates = {date.fromisoformat(row["checkin_date"]) for row in rows}
    today = date.today()
    cursor = today if today in dates else today - timedelta(days=1)
    streak = 0
    while cursor in dates:
        streak += 1
        cursor -= timedelta(days=1)
    return streak

@app.route("/")
def index():
    return redirect(url_for("dashboard") if session.get("admin") else url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("admin"):
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        expected_user = os.environ.get("ADMIN_USERNAME", "")
        expected_password = os.environ.get("ADMIN_PASSWORD", "")
        if not expected_user or not expected_password:
            flash("Önce ADMIN_USERNAME ve ADMIN_PASSWORD ortam değişkenlerini ayarlamalısın.", "error")
        elif request.form.get("username", "") == expected_user and check_password_hash(
            generate_password_hash(expected_password), request.form.get("password", "")
        ):
            session.clear()
            session["admin"] = True
            return redirect(url_for("dashboard"))
        else:
            flash("Kullanıcı adı veya şifre yanlış.", "error")
    return render_template("login.html")

@app.post("/logout")
@admin_required
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
@admin_required
def dashboard():
    db = get_db()
    members = db.execute("SELECT * FROM members ORDER BY display_name COLLATE NOCASE").fetchall()
    member_data = [{"member": m, "streak": current_streak(m["id"])} for m in members]
    today_count = db.execute("SELECT COUNT(*) FROM checkins WHERE checkin_date=?", (date.today().isoformat(),)).fetchone()[0]
    events = db.execute("SELECT * FROM events WHERE event_date >= ? ORDER BY event_date LIMIT 5", (date.today().isoformat(),)).fetchall()
    return render_template("dashboard.html", members=member_data, total=len(members),
                           today_count=today_count, events=events, today=date.today().isoformat())

@app.route("/members", methods=["POST"])
@admin_required
def add_member():
    username = request.form.get("username", "").strip().lstrip("@")
    display_name = request.form.get("display_name", "").strip()
    if not username or not display_name:
        flash("Kullanıcı adı ve görünen ad gerekli.", "error")
    else:
        try:
            get_db().execute("INSERT INTO members(username, display_name, created_at) VALUES(?,?,?)",
                             (username, display_name, date.today().isoformat()))
            get_db().commit()
            flash("Üye eklendi.", "success")
        except sqlite3.IntegrityError:
            flash("Bu TikTok kullanıcı adı zaten kayıtlı.", "error")
    return redirect(url_for("dashboard"))

@app.post("/members/<int:member_id>/delete")
@admin_required
def delete_member(member_id):
    get_db().execute("DELETE FROM members WHERE id=?", (member_id,))
    get_db().commit()
    flash("Üye silindi.", "success")
    return redirect(url_for("dashboard"))

@app.post("/members/<int:member_id>/checkin")
@admin_required
def checkin(member_id):
    db = get_db()
    exists = db.execute("SELECT id FROM members WHERE id=?", (member_id,)).fetchone()
    if exists:
        try:
            db.execute("INSERT INTO checkins(member_id, checkin_date) VALUES(?,?)",
                       (member_id, date.today().isoformat()))
            db.commit()
            flash("Bugünkü seri kaydedildi.", "success")
        except sqlite3.IntegrityError:
            flash("Bu üyenin bugünkü katılımı zaten kaydedilmiş.", "error")
    return redirect(url_for("dashboard"))

@app.route("/events", methods=["GET", "POST"])
@admin_required
def events():
    db = get_db()
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        event_date = request.form.get("event_date", "").strip()
        description = request.form.get("description", "").strip()
        if title and event_date:
            db.execute("INSERT INTO events(title,event_date,description,created_at) VALUES(?,?,?,?)",
                       (title, event_date, description, date.today().isoformat()))
            db.commit()
            flash("Etkinlik eklendi.", "success")
            return redirect(url_for("events"))
        flash("Etkinlik adı ve tarihi gerekli.", "error")
    all_events = db.execute("SELECT * FROM events ORDER BY event_date").fetchall()
    return render_template("events.html", events=all_events)

@app.post("/events/<int:event_id>/delete")
@admin_required
def delete_event(event_id):
    get_db().execute("DELETE FROM events WHERE id=?", (event_id,))
    get_db().commit()
    flash("Etkinlik silindi.", "success")
    return redirect(url_for("events"))

@app.route("/commands")
@admin_required
def commands():
    return render_template("commands.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
