# StudyBuddy


 Python-based student productivity application designed to help students manage academic responsibilities, track study habits, and collaborate with other students through group study sessions.



 # Features 

 - Create, edit, and remove assignments
 - track assignment deadlines, proorities, and completion status
 - log individual study hours
 - view academic progress through data analysis and visualizations
 - create collaborative study sessions
 - join and leave study sessions
 - view session details and participants, and available spots
 - store user information and activity persistently using SQLite

 # Technologies used
 - Python
 - SQLite
 - Streamlit
 - Matplotlib
 - Git and Github

 # Installation and usage
 - clone the GitHub repository
 - navigate to the StudyBuddy project directory
 - install the required dependencies using:
        python -m pip install -r requirements.txt
- launch the application using:
        python -m streamlit run app.py
- enter a username to begin using the application

# Project Data
StudyBuddy does not require an external dataset. Data is generated through user interactions with the application and stored locally in a SQLite database called studybuddy.db. The required database tables are automatically initialized when the application runs.


# Testing

Automated tests are used to verify database operations, assignment management, study hour tracking, and collaborative study session functionality.

# Team Members
Wendy Moreno and Renee Zachariah