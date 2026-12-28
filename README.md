# University Course Registration & Academic Grading Platform

A standalone academic registry system managing semester courses, prerequisite chains, schedule conflicts, credit caps, and weighted GPA calculations.

## Architecture
* `models.py`: Courses, prerequisites, student profiles, and grade submissions.
* `exceptions.py`: Prerequisite failures, capacity overflows, and scheduling collision errors.
* `services.py`: Weighted GPA calculation engine and course registration coordinator.
* `tests/`: Automated unit and academic policy test suite.

## Quick Start
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pytest
