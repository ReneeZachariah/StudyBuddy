import streamlit as st
from datetime import date
import sqlite3
from user_assignment import Assignment
import new_assig_database as adb


def show_assignments(con, user_id):
    st.header("My Assignments")

    with st.expander("Add a New Assignment", expanded=True):
        with st.form("add_assignment_form"):
            course = st.text_input("Course")
            title = st.text_input("Assignment Title")
            due_date = st.date_input("Due Date")
            priority = st.selectbox("Priority", ["High", "Medium", "Low"])

            submitted = st.form_submit_button("Add Assignment")

            if submitted:
                if not course.strip() or not title.strip():
                    st.error("Please enter both a course and a title")
                else:
                    try:
                        assignment = Assignment(
                            course.strip(), title.strip(), due_date, priority
                        )
                        adb.add_assignment(con, assignment, user_id)

                        st.success("Added successfully!")
                        st.rerun()

                    except sqlite3.IntegrityError:
                        con.rollback()
                        st.error("This assignment already exists")

                    except (ValueError, TypeError) as e:
                        st.error(str(e))

    st.divider()

    st.subheader("My Assignment List")

    assignments = adb.get_assignments(con, user_id)

    if not assignments:
        st.info("You haven't added any assignments yet")
        return

    filter_op = st.selectbox(
        "Filter Assignments",
        ["All", "Incomplete", "Completed", "Upcoming", "Overdue"]
    )

    if filter_op == "Incomplete":
        assignments = adb.get_incomplete(con, user_id)
    elif filter_op == "Completed":
        assignments = adb.get_completed(con, user_id)
    elif filter_op == "Upcoming":
        assignments = adb.get_upcoming(con, user_id)
    elif filter_op == "Overdue":
        assignments = adb.get_overdue(con, user_id)
    else:
        assignments = adb.get_assignments(con, user_id)

    if not assignments:
        st.info("No assignments match this filter.")

    for a in assignments:
        aid = a["assignment_id"]
        completed = bool(a["completed"])

        with st.container(border=True):
            col1, col2 = st.columns([3, 1])

            with col1:
                st.subheader(a["assignment_title"])

                st.write("Course:", a["course"])
                st.write("Due Date:", a["due_date"])
                st.write("Priority:", a["priority"])

                if completed:
                    st.success("Completed")
                elif date.fromisoformat(a["due_date"]) < date.today():
                    st.error("Overdue")
                else:
                    st.info("Incomplete")

            with col2:
                if not completed:
                    if st.button("Mark Complete", key=f"complete_{aid}"):
                        adb.mark_complete(con, aid, user_id)
                        st.rerun()

                if st.button("Delete", key=f"delete_{aid}"):
                    adb.remove_assignment(con, aid, user_id)
                    st.rerun()

            with st.expander("Edit Assignment"):
                with st.form(f"edit_{aid}"):

                    new_course = st.text_input(
                        "Course",
                        value=a["course"]
                    )

                    new_title = st.text_input(
                        "Assignment Title",
                        value=a["assignment_title"]
                    )

                    new_date = st.date_input(
                        "Due Date",
                        value=date.fromisoformat(a["due_date"])
                    )

                    priorities = ["High", "Medium", "Low"]

                    new_priority = st.selectbox(
                        "Priority",
                        priorities,
                        index=priorities.index(a["priority"])
                    )

                    save = st.form_submit_button("Save Changes")

                    if save:
                        if not new_course.strip() or not new_title.strip():
                            st.error("Please fill in all fields.")
                        else:
                            try:
                                adb.edit_assignment(
                                    con,
                                    aid,
                                    user_id,
                                    newtitle=new_title.strip(),
                                    newcourse=new_course.strip(),
                                    newdate=new_date,
                                    newpriority=new_priority
                                )

                                st.success("Assignment updated!")
                                st.rerun()

                            except sqlite3.IntegrityError:
                                con.rollback()
                                st.error("An assignment with this title already exists.")

                            except (ValueError, TypeError) as e:
                                st.error(str(e))