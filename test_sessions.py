from datetime import date, time
from database import *
from study_session import StudySession
from session_database import *

con = get_connection()

create_user_table(con)
create_session_table(con)
create_participant_table(con)

# Create users
user1 = add_user(con, "renee")
user2 = add_user(con, "sarah")
user3 = add_user(con, "alex")

# Create a study session
session = StudySession(
    "Python Review",
    "KSL Library",
    date.today(),
    time(15, 0),
    2
)

session_id = add_session(con, session)

# Join the session
join_session(con, session_id, user1)
join_session(con, session_id, user2)

print(get_participants(con, session_id))

# Test participant limit
try:
    join_session(con, session_id, user3)
except ValueError as e:
    print(e)

# Leave the session
leave_session(con, session_id, user1)

# Alex can now join
join_session(con, session_id, user3)

print(get_participants(con, session_id))

con.close()