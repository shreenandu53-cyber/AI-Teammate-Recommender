"""
Database management for AI-Powered Teammate Recommendation and Selection System.
Supports SQLite out-of-the-box for seamless local deployment and MySQL via connection switch.
"""

import sqlite3
import json
import os
from typing import List, Dict, Any, Optional

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "teammate_recommender.db")

def get_db_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Create database tables if they do not exist."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.executescript("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usn TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        email TEXT NOT NULL,
        department TEXT DEFAULT 'Information Science and Engineering',
        semester INTEGER DEFAULT 5,
        technical_skills TEXT NOT NULL,      -- JSON list: ["Python", "React", "Django"]
        non_technical_skills TEXT NOT NULL,  -- JSON list: ["Leadership", "Communication"]
        interests TEXT NOT NULL,             -- JSON list: ["AI", "Web Development"]
        project_preferences TEXT,            -- e.g. "Full-Stack Web / ML Application"
        availability_hours_per_week INTEGER DEFAULT 15, -- 5 to 35 hours/week
        preferred_role TEXT DEFAULT 'Full Stack Developer',
        bio TEXT,
        team_id INTEGER DEFAULT NULL,
        avatar_seed TEXT
    );

    CREATE TABLE IF NOT EXISTS projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        domain TEXT NOT NULL,               -- e.g. "Artificial Intelligence", "Web Development", "Cloud & IoT"
        required_skills TEXT NOT NULL,      -- JSON list: ["Python", "React", "Scikit-Learn"]
        preferred_team_size INTEGER DEFAULT 4,
        creator_id INTEGER NOT NULL,
        status TEXT DEFAULT 'open',         -- 'open', 'formed', 'in_progress', 'completed'
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (creator_id) REFERENCES students(id)
    );

    CREATE TABLE IF NOT EXISTS teams (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id INTEGER UNIQUE NOT NULL,
        team_name TEXT NOT NULL,
        leader_id INTEGER NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (project_id) REFERENCES projects(id),
        FOREIGN KEY (leader_id) REFERENCES students(id)
    );

    CREATE TABLE IF NOT EXISTS team_members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        team_id INTEGER NOT NULL,
        student_id INTEGER NOT NULL,
        role_in_team TEXT DEFAULT 'Member',
        joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(team_id, student_id),
        FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE CASCADE,
        FOREIGN KEY (student_id) REFERENCES students(id)
    );

    CREATE TABLE IF NOT EXISTS team_invitations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id INTEGER NOT NULL,
        student_id INTEGER NOT NULL,
        status TEXT DEFAULT 'pending',      -- 'pending', 'accepted', 'rejected'
        compatibility_score REAL DEFAULT 0.0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(project_id, student_id),
        FOREIGN KEY (project_id) REFERENCES projects(id),
        FOREIGN KEY (student_id) REFERENCES students(id)
    );
    """)

    conn.commit()
    conn.close()

# ----------------- Student Helper Functions -----------------

def parse_student_row(row: sqlite3.Row) -> Dict[str, Any]:
    if not row:
        return None
    d = dict(row)
    for field in ["technical_skills", "non_technical_skills", "interests"]:
        if field in d and isinstance(d[field], str):
            try:
                d[field] = json.loads(d[field])
            except Exception:
                d[field] = [s.strip() for s in d[field].split(",") if s.strip()]
    return d

def get_all_students(available_only: bool = False) -> List[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    if available_only:
        cursor.execute("SELECT * FROM students WHERE team_id IS NULL ORDER BY name ASC")
    else:
        cursor.execute("SELECT * FROM students ORDER BY name ASC")
    rows = cursor.fetchall()
    conn.close()
    return [parse_student_row(r) for r in rows]

def get_student_by_id(student_id: int) -> Optional[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students WHERE id = ?", (student_id,))
    row = cursor.fetchone()
    conn.close()
    return parse_student_row(row) if row else None

def get_student_by_usn(usn: str) -> Optional[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students WHERE usn = ?", (usn,))
    row = cursor.fetchone()
    conn.close()
    return parse_student_row(row) if row else None

def create_student(data: Dict[str, Any]) -> int:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO students (
            usn, name, email, department, semester,
            technical_skills, non_technical_skills, interests,
            project_preferences, availability_hours_per_week, preferred_role, bio, avatar_seed
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["usn"].strip(),
        data["name"].strip(),
        data["email"].strip(),
        data.get("department", "Information Science and Engineering"),
        data.get("semester", 5),
        json.dumps(data.get("technical_skills", [])),
        json.dumps(data.get("non_technical_skills", [])),
        json.dumps(data.get("interests", [])),
        data.get("project_preferences", ""),
        int(data.get("availability_hours_per_week", 15)),
        data.get("preferred_role", "Developer"),
        data.get("bio", ""),
        data.get("avatar_seed", data["name"].replace(" ", ""))
    ))
    student_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return student_id

def update_student(student_id: int, data: Dict[str, Any]) -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE students SET
            name = ?, email = ?, department = ?, semester = ?,
            technical_skills = ?, non_technical_skills = ?, interests = ?,
            project_preferences = ?, availability_hours_per_week = ?,
            preferred_role = ?, bio = ?
        WHERE id = ?
    """, (
        data["name"],
        data["email"],
        data.get("department", "Information Science and Engineering"),
        data.get("semester", 5),
        json.dumps(data.get("technical_skills", [])),
        json.dumps(data.get("non_technical_skills", [])),
        json.dumps(data.get("interests", [])),
        data.get("project_preferences", ""),
        int(data.get("availability_hours_per_week", 15)),
        data.get("preferred_role", "Developer"),
        data.get("bio", ""),
        student_id
    ))
    conn.commit()
    conn.close()
    return True

# ----------------- Project Helper Functions -----------------

def parse_project_row(row: sqlite3.Row) -> Dict[str, Any]:
    if not row:
        return None
    d = dict(row)
    if "required_skills" in d and isinstance(d["required_skills"], str):
        try:
            d["required_skills"] = json.loads(d["required_skills"])
        except Exception:
            d["required_skills"] = [s.strip() for s in d["required_skills"].split(",") if s.strip()]
    return d

def get_all_projects() -> List[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.*, s.name as creator_name, s.usn as creator_usn,
               t.id as team_id, t.team_name,
               (SELECT COUNT(*) FROM team_members tm WHERE tm.team_id = t.id) as current_member_count
        FROM projects p
        LEFT JOIN students s ON p.creator_id = s.id
        LEFT JOIN teams t ON p.id = t.project_id
        ORDER BY p.id DESC
    """)
    rows = cursor.fetchall()
    projects = []
    for r in rows:
        p = parse_project_row(r)
        projects.append(p)
    conn.close()
    return projects

def get_project_by_id(project_id: int) -> Optional[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.*, s.name as creator_name, s.usn as creator_usn,
               t.id as team_id, t.team_name,
               (SELECT COUNT(*) FROM team_members tm WHERE tm.team_id = t.id) as current_member_count
        FROM projects p
        LEFT JOIN students s ON p.creator_id = s.id
        LEFT JOIN teams t ON p.id = t.project_id
        WHERE p.id = ?
    """, (project_id,))
    row = cursor.fetchone()
    conn.close()
    return parse_project_row(row) if row else None

def create_project(data: Dict[str, Any]) -> int:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO projects (
            title, description, domain, required_skills, preferred_team_size, creator_id, status
        ) VALUES (?, ?, ?, ?, ?, ?, 'open')
    """, (
        data["title"].strip(),
        data["description"].strip(),
        data.get("domain", "General Computer Science"),
        json.dumps(data.get("required_skills", [])),
        int(data.get("preferred_team_size", 4)),
        int(data["creator_id"])
    ))
    project_id = cursor.lastrowid

    # Automatically initialize team with creator as leader
    team_name = f"Team {data['title'][:20].strip()}"
    cursor.execute("""
        INSERT INTO teams (project_id, team_name, leader_id)
        VALUES (?, ?, ?)
    """, (project_id, team_name, int(data["creator_id"])))
    team_id = cursor.lastrowid

    # Add creator as Team Leader
    cursor.execute("""
        INSERT INTO team_members (team_id, student_id, role_in_team)
        VALUES (?, ?, 'Team Leader')
    """, (team_id, int(data["creator_id"])))

    # Mark creator as belonging to team
    cursor.execute("UPDATE students SET team_id = ? WHERE id = ?", (team_id, int(data["creator_id"])))

    conn.commit()
    conn.close()
    return project_id

# ----------------- Team Helper Functions -----------------

def get_team_for_project(project_id: int) -> Optional[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM teams WHERE project_id = ?", (project_id,))
    team_row = cursor.fetchone()
    if not team_row:
        conn.close()
        return None
    team = dict(team_row)

    # Fetch members with student details
    cursor.execute("""
        SELECT tm.id as membership_id, tm.role_in_team, tm.joined_at, s.*
        FROM team_members tm
        JOIN students s ON tm.student_id = s.id
        WHERE tm.team_id = ?
        ORDER BY tm.joined_at ASC
    """, (team["id"],))
    members = [parse_student_row(r) for r in cursor.fetchall()]
    team["members"] = members
    conn.close()
    return team

def add_student_to_team(project_id: int, student_id: int, role: str = "Member") -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM teams WHERE project_id = ?", (project_id,))
    team_row = cursor.fetchone()
    if not team_row:
        conn.close()
        return False
    team_id = team_row["id"]

    cursor.execute("""
        INSERT OR IGNORE INTO team_members (team_id, student_id, role_in_team)
        VALUES (?, ?, ?)
    """, (team_id, student_id, role))
    cursor.execute("UPDATE students SET team_id = ? WHERE id = ?", (team_id, student_id))
    cursor.execute("UPDATE team_invitations SET status = 'accepted' WHERE project_id = ? AND student_id = ?",
                   (project_id, student_id))
    conn.commit()
    conn.close()
    return True

def remove_student_from_team(project_id: int, student_id: int) -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, leader_id FROM teams WHERE project_id = ?", (project_id,))
    team_row = cursor.fetchone()
    if not team_row:
        conn.close()
        return False
    team_id = team_row["id"]
    if team_row["leader_id"] == student_id:
        # Cannot remove team leader directly
        conn.close()
        return False

    cursor.execute("DELETE FROM team_members WHERE team_id = ? AND student_id = ?", (team_id, student_id))
    cursor.execute("UPDATE students SET team_id = NULL WHERE id = ?", (student_id,))
    conn.commit()
    conn.close()
    return True
