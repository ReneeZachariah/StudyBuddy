import pandas as pd
import matplotlib.pyplot as plt

import new_assig_database as db


def get_assignment_df(con, user_id):
    assignments = db.get_assignments(con, user_id)
    df = pd.DataFrame(assignments)

    if df.empty:
        df = pd.DataFrame(columns=[
            "assignment_id",
            "user_id",
            "course",
            "assignment_title",
            "due_date",
            "priority",
            "completed"
        ])

    return df


def convert_dates(df):
    df["due_date"] = pd.to_datetime(df["due_date"])
    return df


def progress(df):
    total = len(df)
    completed = int(df["completed"].sum())
    incomplete = total - completed

    if total == 0:
        percentage = 0
    else:
        percentage = round((completed / total) * 100, 1)

    return {
        "Total assignments": total,
        "Completed": completed,
        "Incomplete": incomplete,
        "Completion Percentage": percentage
    }


def assignments_by_course(df):
    return df.groupby("course").size()


def plot_completion(df):
    completed = int(df["completed"].sum())
    incomplete = len(df) - completed

    labels = ["Completed", "Incomplete"]
    values = [completed, incomplete]

    plt.figure(figsize=(7, 5))
    plt.bar(labels, values)

    plt.title("Progress")
    plt.xlabel("Status")
    plt.ylabel("Number of assignments")
    plt.tight_layout()

    return plt.gcf()