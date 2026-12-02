import streamlit as st
import matplotlib.pyplot as plt
import new_assig_database as adb
import session_database as sdb
import assignment_analysis as analysis


def show_dashboard(con, user_id):
    st.header("My Dashboard")

    # Retrieve user data
    df = analysis.get_assignment_df(con, user_id)
    stats = analysis.progress(df)

    logs = adb.get_logs(con, user_id)
    total_hours = sum(log["study_hours"] for log in logs)

    sessions = sdb.get_user_sessions(con, user_id)

    # Display summary statistics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Assignments", stats["Total assignments"])

    with col2:
        st.metric("Completed Assignments", stats["Completed"])

    with col3:
        st.metric("Total Study Hours", f"{total_hours:.2f}")

    with col4:
        st.metric("Joined Study Sessions", len(sessions))

    st.divider()

    # Assignment completion
    st.subheader("Assignment Progress")

    percentage = stats["Completion Percentage"]

    st.progress(percentage / 100)
    st.write(f"{percentage}% of assignments completed")

    if not df.empty:
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Assignment Completion")
            fig = analysis.plot_completion(df)
            st.pyplot(fig)
            plt.close(fig)

        with col2:
            st.subheader("Assignments by Course")
            course_counts = analysis.assignments_by_course(df)
            st.bar_chart(course_counts)

    else:
        st.info("Add assignments to see your progress.")

    st.divider()

    # Upcoming assignments
    st.subheader("Upcoming Assignments")

    upcoming = adb.get_upcoming(con, user_id)

    if not upcoming:
        st.info("No upcoming assignments.")
    else:
        for assignment in upcoming:
            with st.container(border=True):
                st.write(assignment["assignment_title"])
                st.write("Course:", assignment["course"])
                st.write("Due Date:", assignment["due_date"])
                st.write("Priority:", assignment["priority"])

    # Overdue assignments
    st.subheader("Overdue Assignments")

    overdue = adb.get_overdue(con, user_id)

    if not overdue:
        st.success("No overdue assignments!")
    else:
        for assignment in overdue:
            st.error(
                f"{assignment['assignment_title']} - "
                f"Due {assignment['due_date']}"
            )