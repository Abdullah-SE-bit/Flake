"""
FLAKE Student Portal - Utility Modules
=======================================

Provides shared helper functions for roll number parsing,
grade/GPA calculations, and file upload handling.
"""

from app.utils.roll_no_parser import parse_roll_no, parse_teacher_id
from app.utils.grade_calculator import (
    grade_to_points,
    calculate_sgpa,
    calculate_cgpa,
    group_courses_by_semester,
)
from app.utils.file_upload import save_uploaded_file, allowed_file

__all__ = [
    "parse_roll_no",
    "parse_teacher_id",
    "grade_to_points",
    "calculate_sgpa",
    "calculate_cgpa",
    "group_courses_by_semester",
    "save_uploaded_file",
    "allowed_file",
]
