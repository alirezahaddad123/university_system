import pytest
from models import UniversityCourse, StudentProfile, CourseTimeSlot, WeekDay

@pytest.fixture
def cs101_course():
    slot = CourseTimeSlot(day=WeekDay.MONDAY, start_hour=10, end_hour=12)
    return UniversityCourse(course_code="CS101", title="Intro to CS", credit_units=3, capacity=2, schedule=[slot])

@pytest.fixture
def cs102_data_structures(cs101_course):
    slot = CourseTimeSlot(day=WeekDay.MONDAY, start_hour=11, end_hour=13) # Collides with CS101
    return UniversityCourse(
        course_code="CS102",
        title="Data Structures",
        credit_units=4,
        capacity=20,
        prerequisite_course_ids=[cs101_course.id],
        schedule=[slot]
    )

@pytest.fixture
def regular_student():
    return StudentProfile(student_number="99201", full_name="Arman", is_on_probation=False)
