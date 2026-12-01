from datetime import date
# Represents one study session
class StudyLog:
    def __init__(self, hours_studied, study_date = None):

        if not isinstance(hours_studied,(int,float)) or isinstance(hours_studied,bool):
            raise TypeError("Study hours just be a number")

        if hours_studied <=0:
            raise ValueError("Study hours must be greater than zero!")

        if study_date is None:
                study_date = date.today()

        if not isinstance(study_date, date):
            raise TypeError("Study date must be a valid date")

        self.hours_studied = float(hours_studied)
        self.study_date = study_date


#Manages multiple study logs
class StudyTimeTracker:

    def __init__(self):
        self.logs = []

    def add(self,log):
        if not isinstance(log, StudyLog):
            raise TypeError("Only StudyLog objects can be added")

        if log in self.logs:
            raise ValueError("This time log was already been added")
            
        self.logs.append(log)

    def total_hours(self):
        total = 0 
        
        for log in self.logs:
            total += log.hours_studied

        return total