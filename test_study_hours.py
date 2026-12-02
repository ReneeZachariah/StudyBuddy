import pytest
import sqlite3
from datetime import date
import database as db
import new_assig_database as adb
from TimeTracker import StudyLog, StudyTimeTracker


@pytest.fixture
def con():
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    db.create_user_table(connection)
    adb.create_log_table(connection)

    yield connection
    connection.close()


def test_add_study_log(con):
    user_id = db.add_user(con, "student1")

    adb.add_log(con, user_id, date.today(), 2.5)

    logs = adb.get_logs(con, user_id)

    assert len(logs) == 1
    assert logs[0]["study_hours"] == 2.5


def test_remove_study_log(con):
    user_id = db.add_user(con, "student1")

    log_id = adb.add_log(con, user_id, date.today(), 2.5)
    adb.remove_log(con, log_id, user_id)

    assert adb.get_logs(con, user_id) == []


def test_total_study_hours():
    tracker = StudyTimeTracker()

    tracker.add(StudyLog(2.5))
    tracker.add(StudyLog(1.5))

    assert tracker.total_hours() == 4.0


def test_invalid_study_hours():
    with pytest.raises(ValueError):
        StudyLog(-2)


def test_zero_study_hours():
    with pytest.raises(ValueError):
        StudyLog(0)


def test_separate_user_logs(con):
    user1 = db.add_user(con, "student1")
    user2 = db.add_user(con, "student2")

    adb.add_log(con, user1, date.today(), 3.0)

    assert len(adb.get_logs(con, user1)) == 1
    assert adb.get_logs(con, user2) == []