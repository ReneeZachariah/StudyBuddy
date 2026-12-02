import streamlit as st
from datetime import date, time
from study_session import StudySession
import session_database as sdb


def show_sessions(con, user_id):

    st.header("Collaborative Study Sessions")

    # Create a study session
    with st.expander("Create a Study Session"):

        with st.form("create_session"):

            title = st.text_input("Session Title")
            location = st.text_input("Location")

            session_date = st.date_input(
                "Date",
                min_value=date.today()
            )

            session_time = st.time_input(
                "Time",
                value=time(12, 0)
            )

            participant_limit = st.number_input(
                "Participant Limit",
                min_value=1,
                max_value=100,
                value=5,
                step=1
            )

            submitted = st.form_submit_button(
                "Create Session"
            )

            if submitted:
                if not title.strip() or not location.strip():
                    st.error("Please fill in all fields.")
                else:
                    try:
                        session = StudySession(
                            title,
                            location,
                            session_date,
                            session_time,
                            participant_limit
                        )

                        sdb.add_session(con, session)

                        st.success("Study session created!")

                    except (ValueError, TypeError) as e:
                        st.error(str(e))

    # Display existing sessions
    st.subheader("All Study Sessions")

    sessions = sdb.get_sessions(con)

    if not sessions:
        st.info("No study sessions have been created yet.")

    for session in sessions:

        participants = sdb.get_participants(
            con,
            session["session_id"]
        )

        with st.container(border=True):

            st.subheader(session["session_title"])

            st.write("Location:", session["location"])
            st.write("Date:", session["session_date"])
            st.write("Time:", session["session_time"])

            st.write(
                f"Participants: {len(participants)}"
                f"/{session['participant_limit']}"
            )

            st.write(
                "Available spots:",
                session["participant_limit"] - len(participants)
            )
                        
            st.write("Participants:")

            if participants:
                for participant in participants:
                    st.write("- " + participant["username"])
            else:
                st.write("No participants yet.")


            has_joined = any(
                participant["user_id"] == user_id
                for participant in participants
            )

            is_full = (
                len(participants) >= session["participant_limit"]
            )

            session_id = session["session_id"]

            # Join or leave session
            if has_joined:
                if st.button(
                    "Leave Session",
                    key=f"leave_{session_id}"
                ):
                    try:
                        sdb.leave_session(con, session_id, user_id)
                        st.rerun()
                    except ValueError as e:
                        st.error(str(e))

            elif is_full:
                st.button(
                    "Session Full",
                    key=f"full_{session_id}",
                    disabled=True
                )

            else:
                if st.button(
                    "Join Session",
                    key=f"join_{session_id}"
                ):
                    try:
                        sdb.join_session(con, session_id, user_id)
                        st.rerun()
                    except ValueError as e:
                        st.error(str(e))
    st.divider()
    st.subheader("My Study Sessions")

    my_sessions = sdb.get_user_sessions(con, user_id)

    if not my_sessions:
        st.info("You haven't joined any study sessions yet.")

    for session in my_sessions:
        with st.container(border=True):
            st.subheader(session["session_title"])
            st.write("Location:", session["location"])
            st.write("Date:", session["session_date"])
            st.write("Time:", session["session_time"])