from datetime import date, time


class StudySession:

    def __init__(self, title, location, session_date,
                 session_time, participant_limit):

        if not title.strip():
            raise ValueError("Session title cannot be empty")

        if not location.strip():
            raise ValueError("Location cannot be empty")

        if not isinstance(session_date, date):
            raise TypeError("Session date must be a date object")

        if not isinstance(session_time, time):
            raise TypeError("Session time must be a time object")

        if not isinstance(participant_limit, int):
            raise TypeError("Participant limit must be an integer")

        if participant_limit <= 0:
            raise ValueError("Participant limit must be greater than zero")

        self.title = title
        self.location = location
        self.session_date = session_date
        self.session_time = session_time
        self.participant_limit = participant_limit
        self.participants = []

    def __str__(self):
        return (
            f"{self.title} | Location: {self.location} | "
            f"Date: {self.session_date} | "
            f"Time: {self.session_time} | "
            f"Participants: {len(self.participants)}/"
            f"{self.participant_limit}"
        )
        
    def join(self, username):

        if username in self.participants:
            raise ValueError("User has already joined this session")

        if len(self.participants) >= self.participant_limit:
            raise ValueError("This study session is full")

        self.participants.append(username)

        return f"{username} successfully joined the session"


    def leave(self, username):

        if username not in self.participants:
            raise ValueError("User is not part of this session")

        self.participants.remove(username)

        return f"{username} successfully left the session"


    def get_participants(self):
        return self.participants.copy()


    def available_spots(self):
        return self.participant_limit - len(self.participants)


    def is_full(self):
        return len(self.participants) >= self.participant_limit

class StudySessionManager:

    def __init__(self):
        self.sessions = []

    def add(self, session):

        if not isinstance(session, StudySession):
            raise TypeError("Only StudySession objects can be added")

        if session in self.sessions:
            raise ValueError("Session already exists")

        self.sessions.append(session)

        return f"{session.title} successfully created"


    def get_sessions(self):
        return self.sessions.copy()


    def get_upcoming(self):
        return [
            s for s in self.sessions
            if s.session_date >= date.today()
        ]


    def get_available(self):
        return [
            s for s in self.get_upcoming()
            if not s.is_full()
        ]