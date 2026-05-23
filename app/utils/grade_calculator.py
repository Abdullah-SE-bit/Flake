"""
FLAKE Student Portal - Grade & GPA Calculator
==============================================

Pure-function utilities for converting letter grades to numeric
grade points, computing semester GPA (SGPA), cumulative GPA (CGPA),
and grouping course records by semester.

All functions are side-effect-free and raise no exceptions on
unexpected input — they return sensible defaults (``0.0`` or empty
containers) instead.
"""

from __future__ import annotations

from typing import Any

# ── grade-point scale ────────────────────────────────────────────
GRADE_POINTS: dict[str, float] = {
    "A+": 4.00,
    "A":  4.00,
    "A-": 3.67,
    "B+": 3.33,
    "B":  3.00,
    "B-": 2.67,
    "C+": 2.33,
    "C":  2.00,
    "C-": 1.67,
    "D":  1.00,
    "F":  0.00,
    "S":  0.00,   # Satisfactory (pass/fail courses)
    "NC": 0.00,   # No Credit
}


def grade_to_points(grade: str) -> float:
    """Convert a letter grade to its numeric grade-point value.

    Parameters
    ----------
    grade:
        Case-insensitive letter grade (e.g. ``"A+"``, ``"b-"``).

    Returns
    -------
    float
        The corresponding grade points, or ``0.0`` if the grade is
        unrecognised or ``None``.

    Examples
    --------
    >>> grade_to_points("A+")
    4.0
    >>> grade_to_points("B-")
    2.67
    >>> grade_to_points("unknown")
    0.0
    """
    if not grade or not isinstance(grade, str):
        return 0.0
    return GRADE_POINTS.get(grade.strip().upper(), 0.0)


def calculate_sgpa(courses: list[dict[str, Any]]) -> float:
    """Calculate the Semester Grade Point Average for a list of courses.

    Parameters
    ----------
    courses:
        Each dictionary **must** contain:

        - ``credit_hours`` (int | float) – the weight of the course.
        - ``grade`` (str) – a letter grade recognised by *GRADE_POINTS*.

        Courses with non-positive credit hours or missing keys are
        silently skipped.

    Returns
    -------
    float
        The weighted GPA rounded to two decimal places, or ``0.0`` if
        no valid courses are supplied.

    Examples
    --------
    >>> calculate_sgpa([
    ...     {"credit_hours": 3, "grade": "A"},
    ...     {"credit_hours": 3, "grade": "B+"},
    ... ])
    3.67
    """
    if not courses:
        return 0.0

    total_quality_points: float = 0.0
    total_credits: float = 0.0

    for course in courses:
        try:
            credits = float(course.get("credit_hours", 0))
            grade = course.get("grade", "")
        except (TypeError, ValueError):
            continue

        if credits <= 0:
            continue

        points = grade_to_points(grade)
        total_quality_points += credits * points
        total_credits += credits

    if total_credits == 0:
        return 0.0

    return round(total_quality_points / total_credits, 2)


def calculate_cgpa(semesters: list[dict[str, Any]]) -> float:
    """Calculate the Cumulative Grade Point Average across semesters.

    Parameters
    ----------
    semesters:
        Each dictionary **must** contain:

        - ``sgpa`` (float) – semester GPA.
        - ``total_credits`` (int | float) – total credit hours for
          that semester.

        Entries with non-positive credits or missing keys are skipped.

    Returns
    -------
    float
        The cumulative weighted GPA rounded to two decimal places,
        or ``0.0`` when no valid data is provided.

    Examples
    --------
    >>> calculate_cgpa([
    ...     {"sgpa": 3.80, "total_credits": 18},
    ...     {"sgpa": 3.50, "total_credits": 15},
    ... ])
    3.66
    """
    if not semesters:
        return 0.0

    weighted_sum: float = 0.0
    total_credits: float = 0.0

    for sem in semesters:
        try:
            sgpa = float(sem.get("sgpa", 0))
            credits = float(sem.get("total_credits", 0))
        except (TypeError, ValueError):
            continue

        if credits <= 0:
            continue

        weighted_sum += sgpa * credits
        total_credits += credits

    if total_credits == 0:
        return 0.0

    return round(weighted_sum / total_credits, 2)


def group_courses_by_semester(courses: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    """Group a flat list of course records by their semester number.

    Parameters
    ----------
    courses:
        Each dictionary should contain a ``semester`` key whose value
        is an integer or a string convertible to one.  Courses that
        lack this key or have an unparseable value are placed under
        the ``"Unknown"`` group.

    Returns
    -------
    dict[str, list]
        Keys are human-readable labels like ``"Semester 1"``,
        ``"Semester 3"``, etc., sorted in ascending numeric order.
        An ``"Unknown"`` key appears last if any ungrouped courses
        exist.

    Examples
    --------
    >>> group_courses_by_semester([
    ...     {"name": "Calculus", "semester": 1},
    ...     {"name": "OOP", "semester": 3},
    ...     {"name": "English", "semester": 1},
    ... ])
    {'Semester 1': [...], 'Semester 3': [...]}
    """
    if not courses:
        return {}

    buckets: dict[int | None, list[dict[str, Any]]] = {}

    for course in courses:
        raw = course.get("semester")
        try:
            sem_num: int | None = int(raw)
        except (TypeError, ValueError):
            sem_num = None

        buckets.setdefault(sem_num, []).append(course)

    # Build the output dict with sorted numeric keys first.
    result: dict[str, list[dict[str, Any]]] = {}
    for key in sorted(k for k in buckets if k is not None):
        result[f"Semester {key}"] = buckets[key]

    # Append unknowns at the end.
    if None in buckets:
        result["Unknown"] = buckets[None]

    return result
