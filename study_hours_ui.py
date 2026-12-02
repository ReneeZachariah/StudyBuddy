import streamlit as st
from datetime import date
import new_assig_database as adb
from TimeTracker import StudyLog, StudyTimeTracker


def show_study_hours(con, user_id):



    st.header(" Study Hours Tracker")
    st.subheader("Record Study Time")

    with st.form("add_study_log"):

        hours = st.number_input(
            "How many hours did you study?",
            min_value=0.1,
            max_value=24.0,
            value=1.0,
            step=0.5
        )

        study_date = st.date_input(
            "Date Studied",
            value=date.today()
        )

        submitted = st.form_submit_button("Save Study Hours")

        if submitted:

            try:
                # Create a StudyLog object
                log = StudyLog(hours, study_date)

                # Save the study log to the database
                adb.add_log(
                    con,
                    user_id,
                    log.study_date,
                    log.hours_studied
                )

                st.success("Study hours recorded successfully!")
                st.rerun()

            except (ValueError, TypeError) as e:
                st.error(str(e))

    st.divider()
    st.subheader("My Study History")

    logs = adb.get_logs(con, user_id)

    if not logs:
        st.info("You haven't recorded any study hours yet.")
        return
    tracker = StudyTimeTracker()

    for entry in logs:

        log = StudyLog(
            entry["study_hours"],
            date.fromisoformat(entry["study_date"])
        )

        tracker.add(log)

    total = tracker.total_hours()

    st.metric(
        label="Total Hours Studied",
        value=f"{total:.2f} hours"
    )

    st.divider()
    st.subheader("Study Log Details")

    for entry in logs:

        log_id = entry["log_id"]

        with st.container(border=True):

            col1, col2 = st.columns([3, 1])

            with col1:

                st.write(" Date:", entry["study_date"])

                st.write(
                    " Hours Studied:",
                    f"{entry['study_hours']:.2f}"
                )

            with col2:

                if st.button(
                    "Delete",
                    key=f"delete_log_{log_id}"
                ):

                    adb.remove_log(con, log_id, user_id)

                    st.success("Study log deleted!")
                    st.rerun()