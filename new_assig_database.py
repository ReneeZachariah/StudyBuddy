import sqlite3
from datetime import date, timedelta
from user_assignment import Assignment, AssignmentTrackingFeatures
from database import get_connection

con = get_connection()

def create_assign_table(con):
    con.execute("""
        CREATE TABLE IF NOT EXISTS assignment_new(
            assignment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            course TEXT NOT NULL,
            assignment_title TEXT NOT NULL,
            due_date TEXT NOT NULL,
            priority TEXT NOT NULL,
            completed INTEGER DEFAULT 0,
            FOREIGN KEY(user_id) REFERENCES users(user_id),
            UNIQUE(assignment_title, course, user_id)
        )
    """)

    con.commit()

def add_assignment(con, assig, user_id):
    cursor = con.execute("""
        INSERT INTO assignment_new(user_id,course, assignment_title, due_date, priority, completed)
        VALUES (?,?,?,?,?,?)"""
        ,(user_id,assig.course, assig.assignment_title, assig.due_date.isoformat(), assig.priority, int(assig.completed))
    )

    assignment_id = cursor.lastrowid
    con.commit()
    return assignment_id

def remove_assignment(con, assig_id, user_id):
    cursor = con.execute("""
        DELETE FROM assignment_new
        WHERE assignment_id = ? AND user_id = ?
    """,(assig_id, user_id))

    if cursor.rowcount == 0:
        raise ValueError("Assignment does not exist")

    con.commit()

def get_assigid(con,title,course, user_id):

    value = con.execute("""
        SELECT assignment_id
        FROM assignment_new
        WHERE assignment_title = ?
        AND course = ?
        AND user_id = ?
    """,(title,course, user_id))

    result = value.fetchone()

    if result is None:
        return None

    return result[0]

def get_assignments(con, user_id):
    
    value = con.execute("""
        SELECT *
        FROM assignment_new
        WHERE user_id = ?
    """,(user_id,))
    
    total = [dict(row) for row in value.fetchall()]
    return total

def edit_assignment(con, assig_id,user_id,newtitle = None, newcourse = None, newdate = None, newpriority = None):
    if newdate is not None:
        if not isinstance(newdate,date):
            raise TypeError("Due date must be a valid date")
        newdate = newdate.isoformat()

    if newpriority is not None:
        if newpriority not in ["High","Medium","Low"]:
            raise ValueError("Priority must be High, Medium, or Low")

    cursor = con.execute("""
        UPDATE assignment_new
        SET assignment_title = COALESCE(?, assignment_title),
            course = COALESCE(?, course),
            due_date = COALESCE(?, due_date) ,
            priority = COALESCE(?, priority)
        WHERE assignment_id = ? AND user_id = ?
    """,(newtitle, newcourse, newdate, newpriority, assig_id, user_id))

    con.commit()
    if cursor.rowcount == 0:
        
        raise ValueError("Assignment not found")

def mark_complete(con, assig_id, user_id):
    
    con.execute("""
        UPDATE assignment_new
        SET completed = 1
        WHERE assignment_id = ? AND user_id = ?
    """,(assig_id,user_id))

    con.commit()

def retrieve(con, query,parameters=()):
    cursor = con.execute(query, parameters)
    assigs = [dict(row) for row in cursor.fetchall()]
    return assigs

def get_completed(con,user_id):
    return retrieve(con,"""
        SELECT *
        FROM assignment_new
        WHERE completed = 1 AND user_id = ?
    """,(user_id,))

def get_incomplete(con, user_id):
    return retrieve(con,"""
        SELECT *
        FROM assignment_new
        WHERE completed = 0 AND user_id =?
    """,(user_id,))

def get_upcoming(con,user_id):
    today = date.today()
    next_wk = today + timedelta(days = 7)
    return retrieve(con,"""
        SELECT *
        FROM assignment_new
        WHERE user_id = ?
        AND due_date BETWEEN ? AND ?
        AND completed = 0
    """,(user_id,today.isoformat(), next_wk.isoformat()))

def get_overdue(con, user_id):
    today = date.today()

    return retrieve(con,"""
        SELECT *
        FROM assignment_new
        WHERE user_id = ?
        AND due_date < ?
        AND completed = 0
    """,(user_id, today.isoformat()))

def create_log_table(con):
    con.execute("""
        CREATE TABLE IF NOT EXISTS study_log_new(
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            study_date TEXT NOT NULL,
            study_hours REAL NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(user_id)
            )
    """)
    con.commit()

def add_log(con,user, studydate, hours):
    if not isinstance (studydate, date):
        raise TypeError("must be a valid type")
    if hours <= 0:
        raise ValueError("study hours must be positive")

    val = con.execute("""
        INSERT INTO study_log_new(user_id, study_date, study_hours)
        VALUES (?,?,?)
    """,(user, studydate.isoformat(), hours))

    con.commit()
    return val.lastrowid

def remove_log(con, logid, user):
    val = con.execute("""
        DELETE FROM study_log_new
        WHERE log_id =? AND user_id=?
    """,(logid,user))

    con.commit()

    if val.rowcount == 0:
        raise ValueError("log not found for this user")

def get_logs(con, user):
    return retrieve(con,"""
        SELECT *
        FROM study_log_new
        WHERE user_id = ?
    """,(user,))
