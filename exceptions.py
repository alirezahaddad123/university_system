class UniversityException(Exception):
    """Base domain exception for university registrar platform."""
    pass

class ValidationError(UniversityException):
    pass

class PrerequisiteNotMetError(UniversityException):
    pass

class CourseCapacityFullError(UniversityException):
    pass

class CreditLimitExceededError(UniversityException):
    pass

class ScheduleConflictError(UniversityException):
    pass
