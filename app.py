import streamlit as st
import database as db
import session_database as sdb
import new_assig_database as adb
from session_ui import show_sessions
from assignment_ui import show_assignments
from study_hours_ui import show_study_hours
from dashboard_ui import show_dashboard

st.set_page_config(
    page_title="StudyBuddy",
    page_icon="📚",
    layout="wide"
)

# Initialize database
con = db.get_connection()

db.create_user_table(con)
sdb.create_session_table(con)
sdb.create_participant_table(con)
adb.create_assign_table(con)
adb.create_log_table(con)

st.title("📚 StudyBuddy")

# Identify current user
username = st.sidebar.text_input("Enter your username")

if not username.strip():
    st.info("Enter your username to get started!")
    con.close()
    st.stop()

user_id = db.add_user(con, username)

st.sidebar.write(f"Welcome, {username}!")

# Application navigation
tab1, tab2, tab3, tab4 = st.tabs([
    "Dashboard",
    "Assignments",
    "Study Hours",
    "Study Groups"
])

with tab1:
    show_dashboard(con, user_id)

with tab2:
    show_assignments(con, user_id)

with tab3:
    show_study_hours(con, user_id)

with tab4:
    show_sessions(con, user_id)

con.close()