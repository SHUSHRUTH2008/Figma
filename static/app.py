"""Saveetha Engineering College - Event Registration
Run:  python app.py   ->  http://127.0.0.1:5000
"""
import csv
import io
import os
import random
import re
import sqlite3
from datetime import datetime, date
from functools import wraps

from flask import (Flask, Response, abort, flash, g, redirect,
                   render_template, request, session, url_for)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-me")
DB_PATH = os.environ.get("DB_PATH", os.path.join(BASE_DIR, "events.db"))
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")

CATEGORIES = ["Technical", "Workshop", "Cultural", "Sports", "Placement"]
DEPARTMENTS = [
    "Artificial Intelligence and Machine Learning", "Computer Science and Engineering",
    "Information Technology", "Electronics and Communication",
    "Electrical and Electronics", "Mechanical", "Civil", "Biomedical", "Other",
]
YEARS = ["I Year", "II Year", "III Year", "IV Year"]

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    category TEXT NOT NULL,
    description TEXT NOT NULL,
    venue TEXT NOT NULL,
    event_date TEXT NOT NULL,
    start_time TEXT NOT NULL,
    capacity INTEGER NOT NULL,
    fee INTEGER NOT NULL DEFAULT 0,
    organizer TEXT NOT NULL,
    team_max INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS registrations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    ticket_code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    reg_no TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT NOT NULL,
    department TEXT NOT NULL,
    year TEXT NOT NULL,
    team_name TEXT,
    team_size INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    UNIQUE (event_id, email)
);
"""

# Sample events - edit or delete them from the admin dashboard.
SEED = [
    ("Code Sprint 2027: 24-hour Hackathon", "Technical",
     "Build a working prototype in 24 hours. Problem statements are released at the opening ceremony; teams present to a panel of faculty and industry mentors.",
     "Main Auditorium", "2027-01-22", "09:00", 120, 200, "Department of AI and ML", 4),
    ("Hands-on ML with scikit-learn", "Workshop",
     "A full-day lab: clean a real dataset, train three models, compare them, and publish a small prediction web page. Bring a laptop with Python 3.10 or later.",
     "Computer Lab 3", "2027-01-15", "10:00", 60, 100, "AI and ML Association", 1),
    ("Margazhi Night: Cultural Evening", "Cultural",
     "Music, dance, and stage plays from every department. Register to perform or to reserve a seat in the audience.",
     "Open Air Theatre", "2027-01-30", "17:30", 400, 0, "Cultural Club", 6),
    ("Inter-department Cricket Cup", "Sports",
     "Knockout format, 12 overs a side. Each department sends one team of up to 11 players plus reserves.",
     "College Ground", "2027-02-05", "08:00", 160, 0, "Sports Committee", 12),
    ("Campus Placement Prep Day", "Placement",
     "Aptitude, group discussion and resume clinics with alumni who work at product and service companies.",
     "Seminar Hall A", "2027-02-12", "09:30", 250, 0, "Training and Placement Cell", 1),
    ("Web Tech Quiz League", "Technical",
     "HTML, CSS, JavaScript, and Django questions in three rounds. Pairs compete; top four pairs go to the live final.",
     "Seminar Hall B", "2027-01-18", "14:00", 80, 50, "Web Technologies Club", 2),
]


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DB_PATH)
    db.executescript(SCHEMA)
    if db.execute("SELECT COUNT(*) FROM events").fetchone()[0] == 0:
        db.executemany(
            "INSERT INTO events (title, category, description, venue, event_date, "
            "start_time, capacity, fee, organizer, team_max) VALUES (?,?,?,?,?,?,?,?,?,?)",
            SEED,
        )
    db.commit()
    db.close()


EVENT_SELECT = (
    "SELECT e.*, (SELECT COUNT(*) FROM registrations r WHERE r.event_id = e.id) AS taken "
    "FROM events e "
)


@app.template_filter("fdate")
def fdate(value):
    try:
        return datetime.strptime(value, "%Y-%m-%d").strftime("%d %b %Y")
    except (TypeError, ValueError):
        return value


@app.template_filter("day")
def day_part(value):
    return datetime.strptime(value, "%Y-%m-%d").strftime("%d")


@app.template_filter("mon")
def mon_part(value):
    return datetime.strptime(value, "%Y-%m-%d").strftime("%b")


@app.template_filter("ftime")
def ftime(value):
    try:
        return datetime.strptime(value, "%H:%M").strftime("%I:%M %p").lstrip("0")
    except (TypeError, ValueError):
        return value


@app.context_processor
def inject_globals():
    return {"CATEGORIES": CATEGORIES, "year_now": date.today().year}


# ---------------------------------------------------------------- public pages
@app.route("/")
def home():
    db = get_db()
    today = date.today().isoformat()
    upcoming = db.execute(
        EVENT_SELECT + "WHERE e.event_date >= ? ORDER BY e.event_date, e.start_time LIMIT 4",
        (today,),
    ).fetchall()
    featured = upcoming[0] if upcoming else None
    total_regs = db.execute("SELECT COUNT(*) FROM registrations").fetchone()[0]
    return render_template("index.html", upcoming=upcoming, featured=featured, total_regs=total_regs)


@app.route("/events")
def events():
    category = request.args.get("category", "")
    q = request.args.get("q", "").strip()
    sql, params = EVENT_SELECT + "WHERE e.event_date >= ? ", [date.today().isoformat()]
    if category in CATEGORIES:
        sql += "AND e.category = ? "
        params.append(category)
    if q:
        sql += "AND (e.title LIKE ? OR e.description LIKE ?) "
        params += [f"%{q}%", f"%{q}%"]
    sql += "ORDER BY e.event_date, e.start_time"
    rows = get_db().execute(sql, params).fetchall()
    return render_template("events.html", events=rows, category=category, q=q)


def get_event_or_404(event_id):
    row = get_db().execute(EVENT_SELECT + "WHERE e.id = ?", (event_id,)).fetchone()
    if row is None:
        abort(404)
    return row


@app.route("/events/<int:event_id>")
def event_detail(event_id):
    return render_template("event_detail.html", event=get_event_or_404(event_id))


EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate(form, event):
    data = {k: form.get(k, "").strip() for k in
            ("name", "reg_no", "email", "phone", "department", "year", "team_name")}
    try:
        data["team_size"] = int(form.get("team_size", "1") or 1)
    except ValueError:
        data["team_size"] = 0
    errors = {}
    if len(data["name"]) < 2:
        errors["name"] = "Enter your full name."
    if not re.fullmatch(r"[A-Za-z0-9]{6,15}", data["reg_no"]):
        errors["reg_no"] = "Use 6 to 15 letters or digits, with no spaces."
    if not EMAIL_RE.match(data["email"]):
        errors["email"] = "Enter a valid email address, like name@example.com."
    if not re.fullmatch(r"[6-9]\d{9}", data["phone"]):
        errors["phone"] = "Enter a 10-digit mobile number that starts with 6, 7, 8, or 9."
    if data["department"] not in DEPARTMENTS:
        errors["department"] = "Choose your department."
    if data["year"] not in YEARS:
        errors["year"] = "Choose your year of study."
    if event["team_max"] > 1:
        if not 1 <= data["team_size"] <= event["team_max"]:
            errors["team_size"] = f"Team size must be between 1 and {event['team_max']}."
        if data["team_size"] > 1 and len(data["team_name"]) < 2:
            errors["team_name"] = "Enter a team name."
    else:
        data["team_size"], data["team_name"] = 1, ""
    return data, errors


def new_ticket_code(db, event_id):
    while True:
        code = f"SEC-{event_id:02d}-{random.randint(10000, 99999)}"
        if not db.execute("SELECT 1 FROM registrations WHERE ticket_code = ?", (code,)).fetchone():
            return code


@app.route("/events/<int:event_id>/register", methods=["GET", "POST"])
def register(event_id):
    event = get_event_or_404(event_id)
    seats_left = event["capacity"] - event["taken"]
    if event["event_date"] < date.today().isoformat():
        flash("Registration for this event has closed.", "error")
        return redirect(url_for("event_detail", event_id=event_id))
    if seats_left <= 0:
        flash("This event is full.", "error")
        return redirect(url_for("event_detail", event_id=event_id))

    values, errors = {}, {}
    if request.method == "POST":
        values, errors = validate(request.form, event)
        if not errors:
            db = get_db()
            code = new_ticket_code(db, event_id)
            try:
                db.execute(
                    "INSERT INTO registrations (event_id, ticket_code, name, reg_no, email, phone, "
                    "department, year, team_name, team_size, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (event_id, code, values["name"], values["reg_no"].upper(), values["email"].lower(),
                     values["phone"], values["department"], values["year"], values["team_name"],
                     values["team_size"], datetime.now().strftime("%Y-%m-%d %H:%M")),
                )
                db.commit()
            except sqlite3.IntegrityError:
                errors["email"] = "This email is already registered for this event."
            else:
                return redirect(url_for("ticket", code=code))
    return render_template("register.html", event=event, seats_left=seats_left,
                           values=values, errors=errors, departments=DEPARTMENTS, years=YEARS)


@app.route("/ticket/<code>")
def ticket(code):
    row = get_db().execute(
        "SELECT r.*, e.title, e.category, e.venue, e.event_date, e.start_time, e.fee "
        "FROM registrations r JOIN events e ON e.id = r.event_id WHERE r.ticket_code = ?",
        (code.upper(),),
    ).fetchone()
    if row is None:
        abort(404)
    import hashlib
    digest = hashlib.sha256(row["ticket_code"].encode()).digest()
    pattern = [(digest[i % 32] >> (i % 8)) & 1 for i in range(81)]
    return render_template("ticket.html", t=row, pattern=pattern)


@app.route("/my-ticket", methods=["GET", "POST"])
def my_ticket():
    if request.method == "POST":
        code = request.form.get("code", "").strip().upper()
        found = get_db().execute("SELECT 1 FROM registrations WHERE ticket_code = ?", (code,)).fetchone()
        if found:
            return redirect(url_for("ticket", code=code))
        flash("No ticket matches that ID. Check it and try again.", "error")
    return render_template("my_ticket.html")


# ------------------------------------------------------------------- admin area
def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("admin_login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        if request.form.get("password") == ADMIN_PASSWORD:
            session["admin"] = True
            nxt = request.args.get("next", "")
            return redirect(nxt if nxt.startswith("/admin") else url_for("admin"))
        flash("Wrong password.", "error")
    return render_template("admin_login.html")


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("home"))


@app.route("/admin")
@admin_required
def admin():
    db = get_db()
    event_filter = request.args.get("event", type=int)
    evs = db.execute(EVENT_SELECT + "ORDER BY e.event_date").fetchall()
    sql = ("SELECT r.*, e.title FROM registrations r JOIN events e ON e.id = r.event_id ")
    params = []
    if event_filter:
        sql += "WHERE r.event_id = ? "
        params.append(event_filter)
    regs = db.execute(sql + "ORDER BY r.id DESC", params).fetchall()
    return render_template("admin.html", events=evs, regs=regs, event_filter=event_filter,
                           categories=CATEGORIES)


@app.route("/admin/events/new", methods=["POST"])
@admin_required
def admin_new_event():
    f = request.form
    try:
        capacity, fee, team_max = int(f["capacity"]), int(f.get("fee") or 0), int(f.get("team_max") or 1)
        datetime.strptime(f["event_date"], "%Y-%m-%d")
        datetime.strptime(f["start_time"], "%H:%M")
        assert f["category"] in CATEGORIES and f["title"].strip() and capacity > 0
    except (KeyError, ValueError, AssertionError):
        flash("The event was not saved. Check that every field is filled in correctly.", "error")
        return redirect(url_for("admin"))
    db = get_db()
    db.execute(
        "INSERT INTO events (title, category, description, venue, event_date, start_time, capacity, "
        "fee, organizer, team_max) VALUES (?,?,?,?,?,?,?,?,?,?)",
        (f["title"].strip(), f["category"], f["description"].strip(), f["venue"].strip(),
         f["event_date"], f["start_time"], capacity, fee, f["organizer"].strip(), max(team_max, 1)),
    )
    db.commit()
    flash("Event added.", "ok")
    return redirect(url_for("admin"))


@app.route("/admin/events/<int:event_id>/delete", methods=["POST"])
@admin_required
def admin_delete_event(event_id):
    db = get_db()
    db.execute("DELETE FROM events WHERE id = ?", (event_id,))
    db.commit()
    flash("Event and its registrations deleted.", "ok")
    return redirect(url_for("admin"))


@app.route("/admin/export.csv")
@admin_required
def admin_export():
    event_id = request.args.get("event", type=int)
    sql = ("SELECT r.ticket_code, e.title, r.name, r.reg_no, r.email, r.phone, r.department, "
           "r.year, r.team_name, r.team_size, r.created_at FROM registrations r "
           "JOIN events e ON e.id = r.event_id ")
    params = []
    if event_id:
        sql += "WHERE r.event_id = ? "
        params.append(event_id)
    rows = get_db().execute(sql + "ORDER BY r.id", params).fetchall()
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Ticket", "Event", "Name", "Register No", "Email", "Phone", "Department",
                "Year", "Team name", "Team size", "Registered at"])
    w.writerows([list(r) for r in rows])
    return Response(buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=registrations.csv"})


@app.errorhandler(404)
def not_found(_e):
    return render_template("404.html"), 404


init_db()

if __name__ == "__main__":
    app.run(debug=True)
