from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Optional
import uuid

class LetterGrade(Enum):
    A_PLUS = ("A+", 4.0)
    A = ("A", 4.0)
    B = ("B", 3.0)
    C = ("C", 2.0)
    D = ("D", 1.0)
    F = ("F", 0.0)

    def __init__(self, label: str, points: float):
        self.label = label
        self.points = points

class WeekDay(Enum):
    SATURDAY = "saturday"
    SUNDAY = "sunday"
    MONDAY = "monday"
    TUESDAY = "tuesday"
    WEDNESDAY = "wednesday"

@dataclass
class CourseTimeSlot:
    day: WeekDay
    start_hour: int
    end_hour: int

    def overlaps_with(self, other: "CourseTimeSlot") -> bool:
        if self.day != other.day:
            return False
        return max(self.start_hour, other.start_hour) < min(self.end_hour, other.end_hour)

@dataclass
class UniversityCourse:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    course_code: str = "CS101"
    title: str = "Intro to Computer Science"
    credit_units: int = 3
    capacity: int = 30
    enrolled_student_ids: List[str] = field(default_factory=list)
    prerequisite_course_ids: List[str] = field(default_factory=list)
    schedule: List[CourseTimeSlot] = field(default_factory=list)

    @property
    def is_full(self) -> bool:
        return len(self.enrolled_student_ids) >= self.capacity

@dataclass
class StudentProfile:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    student_number: str = "400100"
    full_name: str = ""
    is_on_probation: bool = False
    passed_course_ids: List[str] = field(default_factory=list)
    registered_course_ids: List[str] = field(default_factory=list)

    @property
    def max_credit_ceiling(self) -> int:
        if self.is_on_probation:
            return 14
        return 20
