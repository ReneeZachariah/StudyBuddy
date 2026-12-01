import sqlite3
from datetime import date, timedelta
from user_assignment import Assignment, AssignmentTrackingFeatures

con = sqlite3.connect("studybuddy.db")

con.execute("""
    CREATE TABLE IF NOT EXISTS assignment(
        assignment_id INTEGER PRIMARY KEY AUTOINCREMENT,
        course TEXT NOT NULL,
        assignment_title TEXT NOT NULL,
        due_date TEXT NOT NULL,
        priority TEXT NOT NULL,
        completed TEXT DEFAULT 0,
        UNIQUE(assignment_title, course)
)
""")

con.commit()

def add_assignment(con, assig):
    cursor = con.execute("""
        INSERT INTO assignment(course, assignment_title, due_date, priority, completed)
        VALUES (?,?,?,?,?)"""
        ,(assig.course, assig.assignment_title, assig.due_date.isoformat(), assig.priority, int(assig.completed))
    )

    assignment_id = cursor.lastrowid
    con.commit()
    return assignment_id

def remove_assignment(con, assig_id):
    cursor = con.execute("""
        DELETE FROM assignment
        WHERE assignment_id = ?
    """,(assig_id,))

    if cursor.rowcount == 0:
        raise ValueError("Assignment does not exist")

    con.commit()

def get_assigid(con,title,course):

    value = con.execute("""
        SELECT assignment_id
        FROM assignment
        WHERE assignment_title = ? and course = ?
    """,(title,course))

    result = value.fetchone()

    if result is None:
        return None

    return result[0]

def get_assignments(con):
    
    value = con.execute("""
        SELECT *
        FROM assignment
    """)
    
    total = [dict(row) for row in value.fetchall()]
    return total

def edit_assignment(con, assig_id, newtitle = None, newcourse = None, newdate = None, newpriority = None):
    if newdate is not None:
        if not isinstance(newdate,date):
            raise TypeError("Due date must be a valid date")
        newdate = newdate.isoformat()

    if newpriority is not None:
        if newpriority not in ["High","Medium","Low"]:
            raise ValueError("Priority must be High, Medium, or Low")

    con.execute("""
        UPDATE assignment
        SET assignment_title = COALESCE(?, assignment_title),
            course = COALESCE(?, course),
            due_date = COALESCE(?, due_date) ,
            priority = COALESCE(?, priority)
        WHERE assignment_id = ?
    """,(newtitle, newcourse, newdate, newpriority, assig_id))

    con.commit()

def mark_complete(con, assig_id):
    
    con.execute("""
        UPDATE assignment
        SET completed = 1
        WHERE assignment_id = ?
    """,(assig_id,))

    con.commit()

def retrieve(con, query,parameters=()):
    cursor = con.execute(query, parameters)
    assigs = [dict(row) for row in cursor.fetchall()]
    return assigs

def get_completed(con):
    return retrieve(con,"""
        SELECT *
        FROM assignment
        WHERE completed = 1
    """)

def get_incomplete(con):
    return retrieve(con,"""
        SELECT *
        FROM assignment
        WHERE completed = 0
    """)

def get_upcoming(con):
    today = date.today()
    next_wk = today + timedelta(days = 7)
    return retrieve(con,"""
        SELECT *
        FROM assignment
        WHERE due_date BETWEEN ? AND ?
        AND completed = 0
    """,(today.isoformat(), next_wk.isoformat()))

def get_overdue(con):
    today = date.today()

    return retrieve(con,"""
        SELECT *
        FROM assignment
        WHERE due_date < ?
        AND completed = 0
    """,(today.isoformat(),))

def create_log_table(con):
    con.execute("""
        CREATE TABLE IF NOT EXISTS study_log(
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            study_date TEXT NOT NULL,
            study_hours REAL NOT NULL
    """)
    con.commit()
