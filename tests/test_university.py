import pytest
from exceptions import PrerequisiteNotMetError, CreditLimitExceededError, ScheduleConflictError, CourseCapacityFullError
from models import UniversityCourse, StudentProfile, CourseTimeSlot, WeekDay, LetterGrade
from services import GpaCalculator, RegistrationManager

@pytest.mark.parametrize("credits_grade_list,expected_gpa", [
    ([(3, LetterGrade.A), (3, LetterGrade.B)], 3.5),
    ([(4, LetterGrade.A), (2, LetterGrade.C)], 3.33),
    ([(3, LetterGrade.F), (3, LetterGrade.D)], 0.5),
])
def test_gpa_weighted_calculation(credits_grade_list, expected_gpa):
    course_grade_pairs = [
        (UniversityCourse(credit_units=c), grade) for c, grade in credits_grade_list
    ]
    gpa = GpaCalculator.calculate_gpa(course_grade_pairs)
    assert gpa == expected_gpa

def test_missing_prerequisite_blocks_enrollment(cs101_course, cs102_data_structures, regular_student):
    manager = RegistrationManager()
    manager.register_course(cs101_course)
    manager.register_course(cs102_data_structures)
    manager.register_student(regular_student)

    # Student hasn't passed CS101 yet
    with pytest.raises(PrerequisiteNotMetError):
        manager.enroll_student_in_course(regular_student.id, cs102_data_structures.id)

def test_schedule_overlap_collision(cs101_course, regular_student):
    # Create another course on Monday from 10 to 12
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
    regular_student.is_on_probation = True # Cap is 14 credits
    c1 = UniversityCourse(course_code="C1", credit_units=4)
    c2 = UniversityCourse(course_code="C2", credit_units=4)
    c3 = UniversityCourse(course_code="C3", credit_units=4)
    c4 = UniversityCourse(course_code="C4", credit_units=4) # Total 16

    manager = RegistrationManager()
    for c in [c1, c2, c3, c4]:
        manager.register_course(c)
    manager.register_student(regular_student)

    manager.enroll_student_in_course(regular_student.id, c1.id)
    manager.enroll_student_in_course(regular_student.id, c2.id)
    manager.enroll_student_in_course(regular_student.id, c3.id)

    # 4th course pushes to 16 credits (> 14 cap)
    with pytest.raises(CreditLimitExceededError):
        manager.enroll_student_in_course(regular_student.id, c4.id)
