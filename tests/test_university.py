import pytest
from exceptions import (
    PrerequisiteNotMetError, CreditLimitExceededError, ScheduleConflictError,
    CourseCapacityFullError,
)
from models import UniversityCourse, StudentProfile, CourseTimeSlot, WeekDay, LetterGrade
from services import GpaCalculator, RegistrationManager


@pytest.mark.parametrize("credits_grade_list,expected_gpa", [
    ([(3, LetterGrade.A), (3, LetterGrade.B)], 3.5),
    ([(4, LetterGrade.A), (2, LetterGrade.C)], 3.33),
    ([(3, LetterGrade.F), (3, LetterGrade.D)], 0.5),
    ([(1, LetterGrade.PLUS_A), (4, LetterGrade.B)], 3.2),
    ([(2, LetterGrade.PLUS_A), (3, LetterGrade.A)], 4.0),
])
def test_gpa_weighted_calculation(credits_grade_list, expected_gpa):
    pairs = [(UniversityCourse(credit_units=c), g) for c, g in credits_grade_list]
    assert GpaCalculator.calculate_gpa(pairs) == expected_gpa


def test_missing_prerequisite_blocks_enrollment(cs101_course, cs102_data_structures, regular_student):
    manager = RegistrationManager()
    manager.register_course(cs101_course)
    manager.register_course(cs102_data_structures)
    manager.register_student(regular_student)

    with pytest.raises(PrerequisiteNotMetError):
        manager.enroll_student_in_course(regular_student.id, cs102_data_structures.id)


def test_schedule_overlap_collision(cs101_course, regular_student):
    slot = CourseTimeSlot(day=WeekDay.MONDAY, start_hour=10, end_hour=12)
    math_course = UniversityCourse(course_code="MATH101", credit_units=3, schedule=[slot])
    manager = RegistrationManager()
    manager.register_course(cs101_course)
    manager.register_course(math_course)
    manager.register_student(regular_student)

    manager.enroll_student_in_course(regular_student.id, cs101_course.id)
    with pytest.raises(ScheduleConflictError):
        manager.enroll_student_in_course(regular_student.id, math_course.id)


def test_probation_credit_cap_exceeded(regular_student):
    regular_student.is_on_probation = True  # cap is 14 credits
    courses = [UniversityCourse(course_code=f"C{i}", credit_units=4) for i in range(1, 5)]
    manager = RegistrationManager()
    for course in courses:
        manager.register_course(course)
    manager.register_student(regular_student)

    for course in courses[:3]:
        manager.enroll_student_in_course(regular_student.id, course.id)
    with pytest.raises(CreditLimitExceededError):
        manager.enroll_student_in_course(regular_student.id, courses[3].id)


def test_full_course_blocks_enrollment(regular_student):
    course = UniversityCourse(capacity=1, enrolled_student_ids=["other"])
    manager = RegistrationManager()
    manager.register_course(course)
    manager.register_student(regular_student)

    with pytest.raises(CourseCapacityFullError):
        manager.enroll_student_in_course(regular_student.id, course.id)


def test_submit_final_grade_marks_course_passed(cs101_course, regular_student):
    manager = RegistrationManager()
    manager.register_course(cs101_course)
    manager.register_student(regular_student)
    manager.enroll_student_in_course(regular_student.id, cs101_course.id)

    manager.submit_final_grade(regular_student.id, cs101_course.id, LetterGrade.A)

    assert cs101_course.id in regular_student.passed_course_ids
    assert cs101_course.id not in regular_student.registered_course_ids


@pytest.mark.xfail(reason="Tuition calculation is not implemented yet")
def test_tuition_calculation(regular_student):
    manager = RegistrationManager()
    manager.register_student(regular_student)
    assert manager.calculate_tuition(regular_student.id) == 0
