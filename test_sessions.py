import pytest
import sqlite3
from datetime import date, time

import database as db
import session_database as sdb
from study_session import StudySession


@pytest.fixture
def con():
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    db.create_user_table(connection)
    sdb.create_session_table(connection)
    sdb.create_participant_table(connection)

    yield connection

    connection.close()


@pytest.fixture
def session_id(con):
    session = StudySession(
        "Python Review",
        "KSL",
        date.today(),
        time(15, 0),
        2
    )

    return sdb.add_session(con, session)


def test_create_user(con):
    user_id = db.add_user(con, "renee")

    assert user_id is not None
    assert db.get_user_id(con, "renee") == user_id


def test_duplicate_username(con):
    first_id = db.add_user(con, "renee")
    second_id = db.add_user(con, "renee")

    assert first_id == second_id
    assert len(db.get_users(con)) == 1


def test_empty_username(con):
    with pytest.raises(ValueError):
        db.add_user(con, "")


def test_nonexistent_user(con):
    assert db.get_user_id(con, "unknown") is None


def test_create_session(con, session_id):
    sessions = sdb.get_sessions(con)

    assert len(sessions) == 1
    assert sessions[0]["session_id"] == session_id
    assert sessions[0]["session_title"] == "Python Review"
    assert sessions[0]["location"] == "KSL"
    assert sessions[0]["participant_limit"] == 2


def test_invalid_participant_limit():
    with pytest.raises(ValueError):
        StudySession(
            "Python Review",
            "KSL",
            date.today(),
            time(15, 0),
            0
        )


def test_empty_sessions(con):
    assert sdb.get_sessions(con) == []



def test_join_session(con, session_id):
    user_id = db.add_user(con, "renee")

    sdb.join_session(con, session_id, user_id)

    participants = sdb.get_participants(con, session_id)

    assert len(participants) == 1
    assert participants[0]["user_id"] == user_id
    assert participants[0]["username"] == "renee"


def test_duplicate_join(con, session_id):
    user_id = db.add_user(con, "renee")

    sdb.join_session(con, session_id, user_id)

    with pytest.raises(ValueError):
        sdb.join_session(con, session_id, user_id)

    assert len(sdb.get_participants(con, session_id)) == 1


def test_full_session(con, session_id):
    user1 = db.add_user(con, "renee")
    user2 = db.add_user(con, "sarah")
    user3 = db.add_user(con, "alex")

    sdb.join_session(con, session_id, user1)
    sdb.join_session(con, session_id, user2)

    with pytest.raises(ValueError):
        sdb.join_session(con, session_id, user3)

    assert len(sdb.get_participants(con, session_id)) == 2


def test_leave_session(con, session_id):
    user_id = db.add_user(con, "renee")

    sdb.join_session(con, session_id, user_id)
    sdb.leave_session(con, session_id, user_id)

    assert sdb.get_participants(con, session_id) == []


def test_leave_unjoined_session(con, session_id):
    user_id = db.add_user(con, "renee")

    with pytest.raises(ValueError):
        sdb.leave_session(con, session_id, user_id)


def test_join_after_participant_leaves(con, session_id):
    user1 = db.add_user(con, "renee")
    user2 = db.add_user(con, "sarah")
    user3 = db.add_user(con, "alex")

    sdb.join_session(con, session_id, user1)
    sdb.join_session(con, session_id, user2)

    sdb.leave_session(con, session_id, user1)
    sdb.join_session(con, session_id, user3)

    participants = sdb.get_participants(con, session_id)

    usernames = {p["username"] for p in participants}

    assert len(participants) == 2
    assert usernames == {"sarah", "alex"}


def test_join_nonexistent_session(con):
    user_id = db.add_user(con, "renee")

    with pytest.raises(ValueError):
        sdb.join_session(con, 999, user_id)


def test_get_user_sessions(con, session_id):
    user1 = db.add_user(con, "renee")
    user2 = db.add_user(con, "sarah")

    sdb.join_session(con, session_id, user1)

    user1_sessions = sdb.get_user_sessions(con, user1)
    user2_sessions = sdb.get_user_sessions(con, user2)

    assert len(user1_sessions) == 1
    assert user1_sessions[0]["session_id"] == session_id
    assert user2_sessions == []


def test_user_sessions_after_leaving(con, session_id):
    user_id = db.add_user(con, "renee")

    sdb.join_session(con, session_id, user_id)
    sdb.leave_session(con, session_id, user_id)

    assert sdb.get_user_sessions(con, user_id) == []


def test_database_persistence(tmp_path):
    db_path = tmp_path / "test_studybuddy.db"

    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row

    db.create_user_table(connection)

    user_id = db.add_user(connection, "renee")

    connection.close()

    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row

    assert db.get_user_id(connection, "renee") == user_id

    connection.close()

