def create_session_table(con):
    con.execute("""
        CREATE TABLE IF NOT EXISTS study_session(
            session_id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_title TEXT NOT NULL,
            location TEXT NOT NULL,
            session_date TEXT NOT NULL,
            session_time TEXT NOT NULL,
            participant_limit INTEGER NOT NULL
                CHECK(participant_limit > 0)
        )
    """)

    con.commit()


def create_participant_table(con):
    con.execute("""
        CREATE TABLE IF NOT EXISTS session_participant(
            session_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            PRIMARY KEY(session_id, user_id),
            FOREIGN KEY(session_id)
                REFERENCES study_session(session_id)
                ON DELETE CASCADE,
            FOREIGN KEY(user_id)
                REFERENCES users(user_id)
        )
    """)

    con.commit()

def add_session(con, session):
    cursor = con.execute("""
        INSERT INTO study_session(
            session_title,
            location,
            session_date,
            session_time,
            participant_limit
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        session.title,
        session.location,
        session.session_date.isoformat(),
        session.session_time.isoformat(),
        session.participant_limit
    ))

    session_id = cursor.lastrowid
    con.commit()

    return session_id

def get_sessions(con):
    cursor = con.execute("""
        SELECT *
        FROM study_session
    """)

    return [dict(row) for row in cursor.fetchall()]

def get_participants(con, session_id):
    cursor = con.execute("""
        SELECT users.user_id, users.username
        FROM session_participant
        JOIN users
            ON session_participant.user_id = users.user_id
        WHERE session_participant.session_id = ?
    """, (session_id,))

    return [dict(row) for row in cursor.fetchall()]


def join_session(con, session_id, user_id):

    with con:
        con.execute("BEGIN IMMEDIATE")

        session = con.execute("""
            SELECT participant_limit
            FROM study_session
            WHERE session_id = ?
        """, (session_id,)).fetchone()

        if session is None:
            raise ValueError("Study session does not exist")

        participants = get_participants(con, session_id)

        if any(p["user_id"] == user_id for p in participants):
            raise ValueError("User has already joined this session")

        if len(participants) >= session["participant_limit"]:
            raise ValueError("Study session is full")

        con.execute("""
            INSERT INTO session_participant(session_id, user_id)
            VALUES (?, ?)
        """, (session_id, user_id))

def leave_session(con, session_id, user_id):
    cursor = con.execute("""
        DELETE FROM session_participant
        WHERE session_id = ? AND user_id = ?
    """, (session_id, user_id))

    if cursor.rowcount == 0:
        con.rollback()
        raise ValueError("User is not a participant")

    con.commit()


def get_user_sessions(con, user_id):
    cursor = con.execute("""
        SELECT study_session.*
        FROM study_session
        JOIN session_participant
            ON study_session.session_id =
               session_participant.session_id
        WHERE session_participant.user_id = ?
    """, (user_id,))

    return [dict(row) for row in cursor.fetchall()]