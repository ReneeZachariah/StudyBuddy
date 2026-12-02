import pandas as pd
import matplotlib.pyplot as plt
<<<<<<< Updated upstream
import assignment_database as db

def get_assignment_df(con):
    assignments = db.get_assignments(con)
=======
import new_assig_database as db

def get_assignment_df(con, user_id):
    assignments = db.get_assignments(con,user_id)
>>>>>>> Stashed changes
    df = pd.DataFrame(assignments)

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
<<<<<<< Updated upstream
=======
        incomplete = 0
        completed = 0
>>>>>>> Stashed changes
    else:
        percentage = round((completed / total) * 100,1)

    return{
        "Total assignments":total,
        "Completed": completed,
        "Incomplete": incomplete,
        "Completion Percentage": percentage
        
    }

def assignments_by_course(df):
    return df.groupby("course").size()

def plot_completion(df):
<<<<<<< Updated upstream
    completed = int(df["completed"].sum())
=======
    if df.empty:
        completed = 0
    else:
        completed = int(df["completed"].sum())
        
>>>>>>> Stashed changes
    incomplete = len(df) - completed

    labels = ["Completed", "Incomplete"]
    values = [completed, incomplete]

    plt.figure(figsize = (7,5))
    plt.bar(labels,values)

    plt.title("Progress")
    plt.xlabel("Status")
    plt.ylabel("Number of assignments")
    plt.tight_layout()
    
    return plt.gcf