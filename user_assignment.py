from datetime import date

class Assignment:
    def __init__(self,course, assignment_title, due_date, priority):
        if priority not in ["High", "Medium","Low"]:
            raise ValueError("Priority must be High, Medium, or Low")
            
        if not isinstance(due_date,date):
            raise TypeError("Due date must be a valid object")
            
        self.course = course
        self.assignment_title = assignment_title
        self.due_date = due_date
        self.priority = priority
        self.completed = False

    def __str__(self):
        status = "Completed" if self.completed else "Incomplete"
        return (f"{self.course}:{self.assignment_title} | Due: {self.due_date} | Priority: {self.priority} | Status :{status}")

    def days_until_due(self):
        today = date.today()
        difference = self.due_date - today
        return difference.days

    def mark_complete(self):
        self.completed = True

class AssignmentTrackingFeatures:

    def __init__(self):
        self.assignments = []
        
    def add(self, assig):
        for a in self.assignments:
            if(a.assignment_title.strip().lower() == assig.assignment_title.strip().lower() and a.course.strip().lower() == assig.course.strip().lower()):
                raise ValueError("This assignment already exists for this course")
                
        self.assignments.append(assig)
        return f"{assig.assignment_title} has been added succesfully"
        
    def remove(self,assig, course):
        for a in self.assignments:
            if (a.assignment_title.strip().lower() == assig.strip().lower() and a.course.strip().lower() == course.strip().lower()):
                self.assignments.remove(a)
                return f"{assig} has been removed"
        
        raise ValueError("Assignment does not exist for this course")

    def edit(self, assignment_title, course, newtitle = None, newcourse = None, newdate = None, newpriority = None):

        for a in self.assignments:
            if(a.assignment_title.lower() == assignment_title.lower() and a.course == course):

                if newtitle is not None:
                    a.assignment_title = newtitle

                if newcourse is not None:
                    a.course = newcourse

                if newdate is not None:
                    a.due_date = newdate

                if newpriority is not None:
                    a.priority = newpriority

                return "Assignment successfully updated"
    
    def get_completed(self):
        if len(self.assignments) == 0:
            return f"There are currently no assignments"
        else:
            return [(a.assignment_title, a.course) for a in self.assignments if a.completed == True]

    def get_upcoming(self):
        if len(self.assignments) == 0:
            return f"There are currently no assignments"
        else:
            return [(a.assignment_title, a.course) for a in self.assignments if 0<= a.days_until_due() <= 7 and a.completed == False]
        
    def get_incomplete(self):
        if len(self.assignments) == 0:
            return f"There are currently no assignments"
        else:
            return [(a.assignment_title, a.course) for a in self.assignments if a.completed == False]

    def get_overdue(self):
        if len(self.assignments) == 0:
            return f"There are currently no assignments"
        else:
            return [(a.assignment_title,a.course) for a in self.assignments if a.days_until_due() < 0 and a.completed == False]

        