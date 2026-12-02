import pytest
import sqlite3
from datetime import date
import database as db
import new_assig_database as adb
from user_assignment import Assignment


@pytest.fixture
def con():
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    db.create_user_table(connection)
    adb.create_assign_table(connection)

    yield connection
    connection.close()


def test_add_assignment(con):
    user_id = db.add_user(con, "student1")
    assignment = Assignment("Python", "Homework", date.today(), "High")

    adb.add_assignment(con, assignment, user_id)

    assignments = adb.get_assignments(con, user_id)

    assert len(assignments) == 1
    assert assignments[0]["assignment_title"] == "Homework"


def test_remove_assignment(con):
    user_id = db.add_user(con, "student1")
    assignment = Assignment("Python", "Homework", date.today(), "High")

    aid = adb.add_assignment(con, assignment, user_id)
    adb.remove_assignment(con, aid, user_id)

    assert adb.get_assignments(con, user_id) == []


def test_edit_assignment(con):
    user_id = db.add_user(con, "student1")
    assignment = Assignment("Python", "Homework", date.today(), "High")

    aid = adb.add_assignment(con, assignment, user_id)
    adb.edit_assignment(con, aid, user_id, newtitle="Final Project")

    assignments = adb.get_assignments(con, user_id)

    assert assignments[0]["assignment_title"] == "Final Project"


def test_mark_complete(con):
    user_id = db.add_user(con, "student1")
    assignment = Assignment("Python", "Homework", date.today(), "High")

    aid = adb.add_assignment(con, assignment, user_id)
    adb.mark_complete(con, aid, user_id)

    assert len(adb.get_completed(con, user_id)) == 1
    assert len(adb.get_incomplete(con, user_id)) == 0


def test_duplicate_assignment(con):
    user_id = db.add_user(con, "student1")
    assignment = Assignment("Python", "Homework", date.today(), "High")

    adb.add_assignment(con, assignment, user_id)

    with pytest.raises(sqlite3.IntegrityError):
        adb.add_assignment(con, assignment, user_id)

    con.rollback()


def test_separate_user_assignments(con):
    user1 = db.add_user(con, "student1")
    user2 = db.add_user(con, "student2")

    assignment = Assignment("Python", "Homework", date.today(), "High")
    adb.add_assignment(con, assignment, user1)

    assert len(adb.get_assignments(con, user1)) == 1
    assert adb.get_assignments(con, user2) == []