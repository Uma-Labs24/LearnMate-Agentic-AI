"""
LearnMate Database Module
SQLite-based persistence for student profiles, roadmaps, and progress tracking.
"""

import sqlite3
import json
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'learnmate.db')


def get_connection():
    """Get a database connection with row_factory for dict-like access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    """Initialize all database tables."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE,
            education_level TEXT,
            branch TEXT,
            career_goal TEXT,
            learning_style TEXT,
            daily_study_hours REAL DEFAULT 1.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS student_skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            skill_name TEXT NOT NULL,
            skill_type TEXT DEFAULT 'technical',
            proficiency TEXT DEFAULT 'beginner',
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS student_interests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            interest TEXT NOT NULL,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS skill_assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            strengths TEXT,
            skill_gaps TEXT,
            overall_level TEXT DEFAULT 'beginner',
            improvement_suggestions TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS roadmaps (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            objective TEXT,
            estimated_duration TEXT,
            phases TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS roadmap_tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            roadmap_id INTEGER NOT NULL,
            phase_index INTEGER NOT NULL,
            task_text TEXT NOT NULL,
            task_type TEXT DEFAULT 'topic',
            is_completed INTEGER DEFAULT 0,
            completed_at TIMESTAMP,
            FOREIGN KEY (roadmap_id) REFERENCES roadmaps(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS course_recommendations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            difficulty TEXT DEFAULT 'beginner',
            duration TEXT,
            skills_covered TEXT,
            reason TEXT,
            resource_url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS activity_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            activity_type TEXT NOT NULL,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
        );
    """)

    conn.commit()
    conn.close()


# ── Student CRUD ──────────────────────────────────────────────────────────────

def save_student(profile: dict) -> int:
    """Insert or update student profile. Returns student_id."""
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.utcnow().isoformat()

    # Use only the fields expected by the SQL query (avoid extra profile keys)
    sql_params = {
        'name': profile.get('name', ''),
        'email': profile.get('email', ''),
        'education_level': profile.get('education_level', 'undergraduate'),
        'branch': profile.get('branch', ''),
        'career_goal': profile.get('career_goal', ''),
        'learning_style': profile.get('learning_style', 'mixed'),
        'daily_study_hours': profile.get('daily_study_hours', 1.0),
        'updated_at': now
    }
    cursor.execute("""
        INSERT INTO students (name, email, education_level, branch, career_goal,
                              learning_style, daily_study_hours, updated_at)
        VALUES (:name, :email, :education_level, :branch, :career_goal,
                :learning_style, :daily_study_hours, :updated_at)
        ON CONFLICT(email) DO UPDATE SET
            name=excluded.name,
            education_level=excluded.education_level,
            branch=excluded.branch,
            career_goal=excluded.career_goal,
            learning_style=excluded.learning_style,
            daily_study_hours=excluded.daily_study_hours,
            updated_at=excluded.updated_at
    """, sql_params)

    conn.execute("DELETE FROM student_skills WHERE student_id=(SELECT id FROM students WHERE email=?)",
                 (profile.get('email'),))
    conn.execute("DELETE FROM student_interests WHERE student_id=(SELECT id FROM students WHERE email=?)",
                 (profile.get('email'),))

    student_id = cursor.execute("SELECT id FROM students WHERE email=?", (profile.get('email'),)).fetchone()['id']

    for skill in profile.get('skills', []):
        cursor.execute("INSERT INTO student_skills (student_id, skill_name, proficiency) VALUES (?,?,?)",
                       (student_id, skill.get('name', skill) if isinstance(skill, dict) else skill, 'intermediate'))

    for interest in profile.get('interests', []):
        cursor.execute("INSERT INTO student_interests (student_id, interest) VALUES (?,?)",
                       (student_id, interest))

    conn.commit()
    conn.close()
    return student_id


def get_student(student_id: int) -> dict:
    """Retrieve a full student profile including skills and interests."""
    conn = get_connection()
    row = conn.execute("SELECT * FROM students WHERE id=?", (student_id,)).fetchone()
    if not row:
        conn.close()
        return {}
    profile = dict(row)
    skills = conn.execute("SELECT skill_name, proficiency FROM student_skills WHERE student_id=?",
                          (student_id,)).fetchall()
    interests = conn.execute("SELECT interest FROM student_interests WHERE student_id=?",
                              (student_id,)).fetchall()
    profile['skills'] = [{'name': s['skill_name'], 'proficiency': s['proficiency']} for s in skills]
    profile['interests'] = [i['interest'] for i in interests]
    conn.close()
    return profile


def get_student_by_email(email: str) -> dict:
    conn = get_connection()
    row = conn.execute("SELECT id FROM students WHERE email=?", (email,)).fetchone()
    conn.close()
    if not row:
        return {}
    return get_student(row['id'])


def list_students() -> list:
    conn = get_connection()
    rows = conn.execute("SELECT id, name, email, career_goal, created_at FROM students ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ── Skill Assessment ──────────────────────────────────────────────────────────

def save_assessment(student_id: int, assessment: dict) -> int:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO skill_assessments (student_id, strengths, skill_gaps, overall_level, improvement_suggestions)
        VALUES (?,?,?,?,?)
    """, (student_id,
          json.dumps(assessment.get('strengths', [])),
          json.dumps(assessment.get('skill_gaps', [])),
          assessment.get('overall_level', 'beginner'),
          json.dumps(assessment.get('improvement_suggestions', []))))
    aid = cursor.lastrowid
    conn.commit()
    conn.close()
    return aid


def get_latest_assessment(student_id: int) -> dict:
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM skill_assessments WHERE student_id=? ORDER BY created_at DESC LIMIT 1",
        (student_id,)).fetchone()
    conn.close()
    if not row:
        return {}
    a = dict(row)
    for key in ('strengths', 'skill_gaps', 'improvement_suggestions'):
        try:
            a[key] = json.loads(a[key]) if a[key] else []
        except Exception:
            a[key] = []
    return a


# ── Roadmap ───────────────────────────────────────────────────────────────────

def save_roadmap(student_id: int, roadmap: dict) -> int:
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.utcnow().isoformat()
    cursor.execute("""
        INSERT INTO roadmaps (student_id, title, description, objective, estimated_duration, phases, updated_at)
        VALUES (?,?,?,?,?,?,?)
    """, (student_id, roadmap.get('title', 'Learning Roadmap'),
          roadmap.get('description', ''), roadmap.get('objective', ''),
          roadmap.get('estimated_duration', ''), json.dumps(roadmap.get('phases', [])), now))
    roadmap_id = cursor.lastrowid

    for phase_idx, phase in enumerate(roadmap.get('phases', [])):
        for task in phase.get('topics', []):
            cursor.execute("""
                INSERT INTO roadmap_tasks (roadmap_id, phase_index, task_text, task_type)
                VALUES (?,?,?,?)
            """, (roadmap_id, phase_idx, task, 'topic'))
        for task in phase.get('exercises', []):
            cursor.execute("""
                INSERT INTO roadmap_tasks (roadmap_id, phase_index, task_text, task_type)
                VALUES (?,?,?,?)
            """, (roadmap_id, phase_idx, task, 'exercise'))
        for task in phase.get('projects', []):
            cursor.execute("""
                INSERT INTO roadmap_tasks (roadmap_id, phase_index, task_text, task_type)
                VALUES (?,?,?,?)
            """, (roadmap_id, phase_idx, task, 'project'))

    conn.commit()
    conn.close()
    return roadmap_id


def get_latest_roadmap(student_id: int) -> dict:
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM roadmaps WHERE student_id=? ORDER BY created_at DESC LIMIT 1",
        (student_id,)).fetchone()
    if not row:
        conn.close()
        return {}
    roadmap = dict(row)
    try:
        roadmap['phases'] = json.loads(roadmap['phases'])
    except Exception:
        roadmap['phases'] = []
    tasks = conn.execute(
        "SELECT * FROM roadmap_tasks WHERE roadmap_id=? ORDER BY phase_index, id",
        (roadmap['id'],)).fetchall()
    roadmap['tasks'] = [dict(t) for t in tasks]
    conn.close()
    return roadmap


def toggle_task(task_id: int, completed: bool) -> bool:
    conn = get_connection()
    now = datetime.utcnow().isoformat() if completed else None
    conn.execute(
        "UPDATE roadmap_tasks SET is_completed=?, completed_at=? WHERE id=?",
        (1 if completed else 0, now, task_id))
    conn.commit()
    conn.close()
    return True


# ── Courses ───────────────────────────────────────────────────────────────────

def save_courses(student_id: int, courses: list) -> None:
    conn = get_connection()
    conn.execute("DELETE FROM course_recommendations WHERE student_id=?", (student_id,))
    for c in courses:
        conn.execute("""
            INSERT INTO course_recommendations
            (student_id, title, description, difficulty, duration, skills_covered, reason, resource_url)
            VALUES (?,?,?,?,?,?,?,?)
        """, (student_id, c.get('title', ''), c.get('description', ''),
              c.get('difficulty', 'beginner'), c.get('duration', ''),
              json.dumps(c.get('skills_covered', [])), c.get('reason', ''),
              c.get('resource_url', '')))
    conn.commit()
    conn.close()


def get_courses(student_id: int) -> list:
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM course_recommendations WHERE student_id=? ORDER BY id",
        (student_id,)).fetchall()
    conn.close()
    courses = []
    for r in rows:
        c = dict(r)
        try:
            c['skills_covered'] = json.loads(c['skills_covered']) if c['skills_covered'] else []
        except Exception:
            c['skills_covered'] = []
        courses.append(c)
    return courses


# ── Chat History ──────────────────────────────────────────────────────────────

def save_chat_message(student_id: int, role: str, content: str) -> None:
    conn = get_connection()
    conn.execute("INSERT INTO chat_history (student_id, role, content) VALUES (?,?,?)",
                 (student_id, role, content))
    conn.commit()
    conn.close()


def get_chat_history(student_id: int, limit: int = 20) -> list:
    conn = get_connection()
    rows = conn.execute(
        "SELECT role, content, created_at FROM chat_history WHERE student_id=? ORDER BY created_at DESC LIMIT ?",
        (student_id, limit)).fetchall()
    conn.close()
    return [dict(r) for r in reversed(rows)]


# ── Activity Log ──────────────────────────────────────────────────────────────

def log_activity(student_id: int, activity_type: str, description: str) -> None:
    conn = get_connection()
    conn.execute(
        "INSERT INTO activity_log (student_id, activity_type, description) VALUES (?,?,?)",
        (student_id, activity_type, description))
    conn.commit()
    conn.close()


def get_recent_activity(student_id: int, limit: int = 10) -> list:
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM activity_log WHERE student_id=? ORDER BY created_at DESC LIMIT ?",
        (student_id, limit)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ── Progress Helpers ──────────────────────────────────────────────────────────

def get_progress_stats(student_id: int) -> dict:
    conn = get_connection()
    roadmap_row = conn.execute(
        "SELECT id FROM roadmaps WHERE student_id=? ORDER BY created_at DESC LIMIT 1",
        (student_id,)).fetchone()
    if not roadmap_row:
        conn.close()
        return {'total': 0, 'completed': 0, 'percentage': 0}

    roadmap_id = roadmap_row['id']
    total = conn.execute("SELECT COUNT(*) as cnt FROM roadmap_tasks WHERE roadmap_id=?",
                         (roadmap_id,)).fetchone()['cnt']
    completed = conn.execute(
        "SELECT COUNT(*) as cnt FROM roadmap_tasks WHERE roadmap_id=? AND is_completed=1",
        (roadmap_id,)).fetchone()['cnt']
    conn.close()
    pct = round((completed / total * 100) if total > 0 else 0, 1)
    return {'total': total, 'completed': completed, 'percentage': pct}
