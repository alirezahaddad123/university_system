from typing import Dict, List
from exceptions import (
    ValidationError, PrerequisiteNotMetError, CourseCapacityFullError,
    CreditLimitExceededError, ScheduleConflictError
)
from models import (
    UniversityCourse, StudentProfile, LetterGrade
)

class GpaCalculator:
    @classmethod
    def calculate_gpa(cls, course_grades: List[tuple]) -> float:
        """Takes a list of tuples: (UniversityCourse, LetterGrade)."""
        if not course_grades:
            return 0.0

        total_quality_points = 0.0
        total_credits = 0

        for course, grade in course_grades:
            points = course.credit_units * grade.points
            total_quality_points += points
            total_credits += course.credit_units

        if total_credits == 0:
            return 0.0

        return round(total_quality_points / total_credits, 2)


class RegistrationManager:
    def __init__(self):
        self.courses: Dict[str, UniversityCourse] = {}
        self.students: Dict[str, StudentProfile] = {}

    def register_course(self, course: UniversityCourse) -> None:
        self.courses[course.id] = course

    def register_student(self, student: StudentProfile) -> None:
        self.students[student.id] = student

    def enroll_student_in_course(self, student_id: str, course_id: str) -> None:
        student = self.students.get(student_id)
        course = self.courses.get(course_id)
        if not student or not course:
            raise ValidationError("Student or course reference invalid.")

        if course_id in student.registered_course_ids:
            raise ValidationError("Student is already enrolled in this course.")
        
        credit_ceiling_max = student.max_credit_ceiling
        if len(course.enrolled_student_ids) >= course.capacity:
            raise CourseCapacityFullError(f"Course {course.course_code} has reached capacity.")

        # Prerequisite check
        for prereq_id in course.prerequisite_course_ids:
            if prereq_id not in student.passed_course_ids:
                raise PrerequisiteNotMetError(f"Missing prerequisite course: {prereq_id}.")

        # Credit ceiling check
        current_credits = sum(self.courses[cid].credit_units for cid in student.registered_course_ids)
        if (current_credits + course.credit_units) > student.credit_ceiling_max:
            raise CreditLimitExceededError("Registration exceeds student's allowed credit limit.")

        # Time slot collision check
        for registered_id in student.registered_course_ids:
            existing_course = self.courses[registered_id]
            for slot_new in course.schedule:
                for slot_exist in existing_course.schedule:
                    if slot_new.overlaps_with(slot_exist):
                        raise ScheduleConflictError(
                            f"Time conflict detected between {course.course_code} and {existing_course.course_code}."
                        )

        course.enrolled_student_ids.append(student.id)
        student.registered_course_ids.append(course.id)

    def submit_final_grade(self, student_id: str, course_id: str, grade: LetterGrade) -> None:
        student = self.students.get(student_id)
        if not student or course_id not in student.registered_course_ids:
            raise ValidationError("Student is not enrolled in this course.")
        student.registered_course_ids.remove(course_id)
        if grade != LetterGrade.F:
            student.passed_course_ids.append(course_id)
