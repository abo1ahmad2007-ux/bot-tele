import sqlite3
import json
import os
from datetime import datetime

DB_PATH = "bot.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    conn = get_conn()
    c = conn.cursor()

    c.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            telegram_id   INTEGER PRIMARY KEY,
            full_name     TEXT,
            college       TEXT,
            year          TEXT,
            governorate   TEXT,
            role          TEXT DEFAULT 'student',
            points        INTEGER DEFAULT 0,
            registered_at TEXT DEFAULT CURRENT_TIMESTAMP,
            is_banned     INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS announcements (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            title      TEXT NOT NULL,
            content    TEXT NOT NULL,
            created_by INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            is_pinned  INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS events (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT NOT NULL,
            description TEXT,
            location    TEXT,
            event_date  TEXT,
            event_time  TEXT,
            created_by  INTEGER,
            created_at  TEXT DEFAULT CURRENT_TIMESTAMP,
            is_active   INTEGER DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS event_registrations (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id      INTEGER,
            user_id       INTEGER,
            registered_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(event_id, user_id)
        );

        CREATE TABLE IF NOT EXISTS study_files (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT NOT NULL,
            file_id     TEXT NOT NULL,
            file_type   TEXT,
            college     TEXT,
            year        TEXT,
            downloads   INTEGER DEFAULT 0,
            uploaded_by INTEGER,
            uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS faqs (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            question   TEXT NOT NULL,
            answer     TEXT NOT NULL,
            category   TEXT DEFAULT 'عام'
        );

        CREATE TABLE IF NOT EXISTS suggestions (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id    INTEGER,
            type       TEXT,
            content    TEXT,
            status     TEXT DEFAULT 'pending',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS polls (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            title      TEXT NOT NULL,
            options    TEXT NOT NULL,
            created_by INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            is_active  INTEGER DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS poll_votes (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            poll_id      INTEGER,
            user_id      INTEGER,
            option_index INTEGER,
            voted_at     TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(poll_id, user_id)
        );

        CREATE TABLE IF NOT EXISTS points_log (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id    INTEGER,
            points     INTEGER,
            reason     TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS activities (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT NOT NULL,
            description TEXT,
            deadline    TEXT,
            is_active   INTEGER DEFAULT 1,
            created_at  TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS activity_registrations (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            activity_id   INTEGER,
            user_id       INTEGER,
            registered_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(activity_id, user_id)
        );

        CREATE TABLE IF NOT EXISTS tools (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT NOT NULL,
            description TEXT,
            url         TEXT,
            emoji       TEXT DEFAULT '🔗'
        );
    """)
    conn.commit()

    # إدراج بيانات أولية
    _seed_data(c, conn)
    conn.close()


def _seed_data(c, conn):
    # أسئلة شائعة افتراضية
    c.execute("SELECT COUNT(*) FROM faqs")
    if c.fetchone()[0] == 0:
        faqs = [
            ("كيف أسجل في الاتحاد؟", "اضغط على زر 📝 تسجيل طالب واتبع الخطوات.", "التسجيل"),
            ("ما هي مواعيد الدوام؟", "الدوام من 8 صباحاً حتى 4 مساءً أيام العمل الرسمية.", "عام"),
            ("كيف أحصل على نقاط؟", "تحصل على نقاط عند التسجيل والمشاركة في الفعاليات والأنشطة.", "النقاط"),
            ("كيف أرفع ملف دراسي؟", "تواصل مع الأدمن لرفع الملفات الدراسية.", "الملفات"),
            ("كيف أقدم شكوى؟", "اضغط على زر 📝 اقتراح أو شكوى وسيصلنا طلبك.", "الشكاوي"),
        ]
        c.executemany("INSERT INTO faqs (question, answer, category) VALUES (?,?,?)", faqs)

    # أدوات افتراضية
    c.execute("SELECT COUNT(*) FROM tools")
    if c.fetchone()[0] == 0:
        tools = [
            ("حاسبة المعدل التراكمي", "احسب معدلك بسهولة", "https://gpa.example.com", "🧮"),
            ("موقع الجامعة", "الموقع الرسمي للجامعة", "https://university.edu.iq", "🏫"),
            ("المكتبة الإلكترونية", "كتب ومراجع علمية مجانية", "https://library.example.com", "📖"),
            ("تقويم الجامعة", "المواعيد والإجازات الرسمية", "https://calendar.example.com", "📅"),
        ]
        c.executemany("INSERT INTO tools (title, description, url, emoji) VALUES (?,?,?,?)", tools)
    
    conn.commit()


# ============ USERS ============
def register_user(telegram_id, full_name, college, year, governorate):
    conn = get_conn()
    try:
        conn.execute("""
            INSERT INTO users (telegram_id, full_name, college, year, governorate)
            VALUES (?,?,?,?,?)
            ON CONFLICT(telegram_id) DO UPDATE SET
                full_name=excluded.full_name,
                college=excluded.college,
                year=excluded.year,
                governorate=excluded.governorate
        """, (telegram_id, full_name, college, year, governorate))
        conn.commit()
        add_points(telegram_id, 10, "تسجيل في الاتحاد")
        return True
    except Exception as e:
        print(f"Error registering user: {e}")
        return False
    finally:
        conn.close()


def get_user(telegram_id):
    conn = get_conn()
    row = conn.execute("SELECT * FROM users WHERE telegram_id=?", (telegram_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_all_users():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM users WHERE is_banned=0").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_user_ids():
    conn = get_conn()
    rows = conn.execute("SELECT telegram_id FROM users WHERE is_banned=0").fetchall()
    conn.close()
    return [r["telegram_id"] for r in rows]


def get_users_count():
    conn = get_conn()
    count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    conn.close()
    return count


def ban_user(telegram_id):
    conn = get_conn()
    conn.execute("UPDATE users SET is_banned=1 WHERE telegram_id=?", (telegram_id,))
    conn.commit()
    conn.close()


def set_user_role(telegram_id, role):
    conn = get_conn()
    conn.execute("UPDATE users SET role=? WHERE telegram_id=?", (role, telegram_id))
    conn.commit()
    conn.close()


# ============ ANNOUNCEMENTS ============
def add_announcement(title, content, created_by, is_pinned=0):
    conn = get_conn()
    conn.execute(
        "INSERT INTO announcements (title, content, created_by, is_pinned) VALUES (?,?,?,?)",
        (title, content, created_by, is_pinned)
    )
    conn.commit()
    conn.close()


def get_announcements(limit=10):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM announcements ORDER BY is_pinned DESC, created_at DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def delete_announcement(ann_id):
    conn = get_conn()
    conn.execute("DELETE FROM announcements WHERE id=?", (ann_id,))
    conn.commit()
    conn.close()


# ============ EVENTS ============
def add_event(title, description, location, event_date, event_time, created_by):
    conn = get_conn()
    conn.execute("""
        INSERT INTO events (title, description, location, event_date, event_time, created_by)
        VALUES (?,?,?,?,?,?)
    """, (title, description, location, event_date, event_time, created_by))
    conn.commit()
    conn.close()


def get_events(active_only=True):
    conn = get_conn()
    q = "SELECT * FROM events"
    if active_only:
        q += " WHERE is_active=1"
    q += " ORDER BY event_date ASC"
    rows = conn.execute(q).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_event(event_id):
    conn = get_conn()
    row = conn.execute("SELECT * FROM events WHERE id=?", (event_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def register_for_event(event_id, user_id):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO event_registrations (event_id, user_id) VALUES (?,?)",
            (event_id, user_id)
        )
        conn.commit()
        add_points(user_id, 5, f"التسجيل في فعالية #{event_id}")
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def get_event_registrations_count(event_id):
    conn = get_conn()
    count = conn.execute(
        "SELECT COUNT(*) FROM event_registrations WHERE event_id=?", (event_id,)
    ).fetchone()[0]
    conn.close()
    return count


def delete_event(event_id):
    conn = get_conn()
    conn.execute("DELETE FROM events WHERE id=?", (event_id,))
    conn.commit()
    conn.close()


# ============ FILES ============
def add_file(title, file_id, file_type, college, year, uploaded_by):
    conn = get_conn()
    conn.execute("""
        INSERT INTO study_files (title, file_id, file_type, college, year, uploaded_by)
        VALUES (?,?,?,?,?,?)
    """, (title, file_id, file_type, college, year, uploaded_by))
    conn.commit()
    conn.close()


def get_files(college=None, year=None):
    conn = get_conn()
    q = "SELECT * FROM study_files WHERE 1=1"
    params = []
    if college:
        q += " AND college=?"
        params.append(college)
    if year:
        q += " AND year=?"
        params.append(year)
    q += " ORDER BY uploaded_at DESC"
    rows = conn.execute(q, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def increment_downloads(file_id_db):
    conn = get_conn()
    conn.execute("UPDATE study_files SET downloads=downloads+1 WHERE id=?", (file_id_db,))
    conn.commit()
    conn.close()


def delete_file(file_id_db):
    conn = get_conn()
    conn.execute("DELETE FROM study_files WHERE id=?", (file_id_db,))
    conn.commit()
    conn.close()


# ============ FAQS ============
def get_faqs():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM faqs ORDER BY category").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_faq(question, answer, category="عام"):
    conn = get_conn()
    conn.execute("INSERT INTO faqs (question, answer, category) VALUES (?,?,?)", (question, answer, category))
    conn.commit()
    conn.close()


def delete_faq(faq_id):
    conn = get_conn()
    conn.execute("DELETE FROM faqs WHERE id=?", (faq_id,))
    conn.commit()
    conn.close()


# ============ SUGGESTIONS ============
def add_suggestion(user_id, stype, content):
    conn = get_conn()
    conn.execute(
        "INSERT INTO suggestions (user_id, type, content) VALUES (?,?,?)",
        (user_id, stype, content)
    )
    conn.commit()
    conn.close()


def get_suggestions(status=None):
    conn = get_conn()
    q = "SELECT s.*, u.full_name FROM suggestions s LEFT JOIN users u ON s.user_id=u.telegram_id"
    if status:
        q += f" WHERE s.status='{status}'"
    q += " ORDER BY s.created_at DESC"
    rows = conn.execute(q).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def update_suggestion_status(sugg_id, status):
    conn = get_conn()
    conn.execute("UPDATE suggestions SET status=? WHERE id=?", (status, sugg_id))
    conn.commit()
    conn.close()


# ============ POLLS ============
def add_poll(title, options, created_by):
    conn = get_conn()
    conn.execute(
        "INSERT INTO polls (title, options, created_by) VALUES (?,?,?)",
        (title, json.dumps(options, ensure_ascii=False), created_by)
    )
    conn.commit()
    conn.close()


def get_polls(active_only=True):
    conn = get_conn()
    q = "SELECT * FROM polls"
    if active_only:
        q += " WHERE is_active=1"
    q += " ORDER BY created_at DESC"
    rows = conn.execute(q).fetchall()
    conn.close()
    result = []
    for r in rows:
        d = dict(r)
        d["options"] = json.loads(d["options"])
        result.append(d)
    return result


def get_poll(poll_id):
    conn = get_conn()
    row = conn.execute("SELECT * FROM polls WHERE id=?", (poll_id,)).fetchone()
    conn.close()
    if row:
        d = dict(row)
        d["options"] = json.loads(d["options"])
        return d
    return None


def vote_poll(poll_id, user_id, option_index):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO poll_votes (poll_id, user_id, option_index) VALUES (?,?,?)",
            (poll_id, user_id, option_index)
        )
        conn.commit()
        add_points(user_id, 2, f"التصويت في استطلاع #{poll_id}")
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def get_poll_results(poll_id):
    conn = get_conn()
    rows = conn.execute(
        "SELECT option_index, COUNT(*) as count FROM poll_votes WHERE poll_id=? GROUP BY option_index",
        (poll_id,)
    ).fetchall()
    conn.close()
    return {r["option_index"]: r["count"] for r in rows}


def close_poll(poll_id):
    conn = get_conn()
    conn.execute("UPDATE polls SET is_active=0 WHERE id=?", (poll_id,))
    conn.commit()
    conn.close()


# ============ POINTS ============
def add_points(user_id, points, reason):
    conn = get_conn()
    conn.execute("UPDATE users SET points=points+? WHERE telegram_id=?", (points, user_id))
    conn.execute(
        "INSERT INTO points_log (user_id, points, reason) VALUES (?,?,?)",
        (user_id, points, reason)
    )
    conn.commit()
    conn.close()


def get_user_points(user_id):
    conn = get_conn()
    row = conn.execute("SELECT points FROM users WHERE telegram_id=?", (user_id,)).fetchone()
    conn.close()
    return row["points"] if row else 0


def get_leaderboard(limit=10):
    conn = get_conn()
    rows = conn.execute(
        "SELECT telegram_id, full_name, points FROM users ORDER BY points DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_points_log(user_id):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM points_log WHERE user_id=? ORDER BY created_at DESC LIMIT 20", (user_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ============ ACTIVITIES ============
def add_activity(title, description, deadline):
    conn = get_conn()
    conn.execute(
        "INSERT INTO activities (title, description, deadline) VALUES (?,?,?)",
        (title, description, deadline)
    )
    conn.commit()
    conn.close()


def get_activities(active_only=True):
    conn = get_conn()
    q = "SELECT * FROM activities"
    if active_only:
        q += " WHERE is_active=1"
    q += " ORDER BY created_at DESC"
    rows = conn.execute(q).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def register_for_activity(activity_id, user_id):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO activity_registrations (activity_id, user_id) VALUES (?,?)",
            (activity_id, user_id)
        )
        conn.commit()
        add_points(user_id, 5, f"التسجيل في نشاط #{activity_id}")
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def get_activity_participants_count(activity_id):
    conn = get_conn()
    count = conn.execute(
        "SELECT COUNT(*) FROM activity_registrations WHERE activity_id=?", (activity_id,)
    ).fetchone()[0]
    conn.close()
    return count


def delete_activity(activity_id):
    conn = get_conn()
    conn.execute("DELETE FROM activities WHERE id=?", (activity_id,))
    conn.commit()
    conn.close()


# ============ TOOLS ============
def get_tools():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM tools").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_tool(title, description, url, emoji="🔗"):
    conn = get_conn()
    conn.execute(
        "INSERT INTO tools (title, description, url, emoji) VALUES (?,?,?,?)",
        (title, description, url, emoji)
    )
    conn.commit()
    conn.close()


def delete_tool(tool_id):
    conn = get_conn()
    conn.execute("DELETE FROM tools WHERE id=?", (tool_id,))
    conn.commit()
    conn.close()
