"""
FLAKE Student Portal - Roll Number & Teacher ID Parser
======================================================

Parses structured identifier strings used across the portal:

* **Student Roll_No** – ``M-22_SE-A-3001``
  → Campus-BatchYear_Department-Section-StudentNumber

* **Teacher ID** – ``T-M-SE-CS-1001``
  → Prefix-Campus-Department-DomainCode-Number

All public functions return ``None`` for fields that cannot be
determined, so callers never need to guard against ``KeyError``.
"""

from __future__ import annotations

import re
from typing import Optional

# ── lookup tables ────────────────────────────────────────────────
DEGREE_MAP: dict[str, str] = {
    "SE": "Software Engineering",
    "AI": "Artificial Intelligence",
    "DS": "Data Science",
    "CY": "Cyber Security",
}

DOMAIN_MAP: dict[str, str] = {
    "CS": "Computing",
    "MT": "Mathematics",
    "CL": "Computing",
    "SS": "Social Sciences",
}

# ── compiled patterns (compiled once at import time) ─────────────
_ROLL_NO_RE = re.compile(
    r"^(?P<campus>[A-Z])"           # single-letter campus code
    r"-(?P<batch>\d{2})"            # two-digit batch year
    r"_(?P<dept>[A-Z]{2,4})"        # 2-4 letter department code
    r"-(?P<section>[A-Z])"          # single-letter section
    r"-(?P<number>\d+)$",           # student number (variable length)
    re.IGNORECASE,
)

_TEACHER_ID_RE = re.compile(
    r"^(?P<prefix>[A-Z])"           # 'T' prefix
    r"-(?P<campus>[A-Z])"           # campus code
    r"-(?P<dept>[A-Z]{2,4})"        # department code
    r"-(?P<domain>[A-Z]{2,4})"      # domain/specialisation code
    r"-(?P<number>\d+)$",           # numeric identifier
    re.IGNORECASE,
)


def parse_roll_no(roll_no: str) -> Optional[dict[str, str | int | None]]:
    """Parse a student Roll_No string into its constituent parts.

    Parameters
    ----------
    roll_no:
        A roll-number string such as ``"M-22_SE-A-3001"``.

    Returns
    -------
    dict | None
        A dictionary with the following keys (all present, some may be
        ``None`` if the corresponding lookup fails):

        - ``campus`` – single-letter campus identifier
        - ``batch_code`` – raw two-digit batch string (e.g. ``"22"``)
        - ``batch_year`` – full four-digit year (e.g. ``2022``)
        - ``department_code`` – abbreviated department (e.g. ``"SE"``)
        - ``department_name`` – human-readable name via *DEGREE_MAP*
        - ``section`` – section letter
        - ``student_number`` – trailing numeric portion
        - ``last_four_digits`` – last four characters of *student_number*
          (used as default password)

        Returns ``None`` outright if *roll_no* is ``None``, empty, or
        does not match the expected pattern.

    Examples
    --------
    >>> parse_roll_no("M-22_SE-A-3001")
    {'campus': 'M', 'batch_code': '22', 'batch_year': 2022, ...}
    >>> parse_roll_no("invalid") is None
    True
    """
    if not roll_no or not isinstance(roll_no, str):
        return None

    match = _ROLL_NO_RE.match(roll_no.strip())
    if not match:
        return None

    campus: str = match.group("campus").upper()
    batch_code: str = match.group("batch")
    dept_code: str = match.group("dept").upper()
    section: str = match.group("section").upper()
    student_number: str = match.group("number")

    # Derive full year – assumes 2000s (handles 00-99).
    try:
        batch_year: int | None = 2000 + int(batch_code)
    except (ValueError, TypeError):
        batch_year = None

    return {
        "campus": campus,
        "batch_code": batch_code,
        "batch_year": batch_year,
        "department_code": dept_code,
        "department_name": DEGREE_MAP.get(dept_code),
        "section": section,
        "student_number": student_number,
        "last_four_digits": student_number[-4:] if len(student_number) >= 4 else student_number,
    }


def parse_teacher_id(teacher_id: str) -> Optional[dict[str, str | None]]:
    """Parse a teacher ID string into its constituent parts.

    Parameters
    ----------
    teacher_id:
        A teacher-ID string such as ``"T-M-SE-CS-1001"``.

    Returns
    -------
    dict | None
        A dictionary with the following keys:

        - ``prefix`` – leading letter (typically ``"T"``)
        - ``campus`` – campus code
        - ``department`` – department abbreviation
        - ``domain_code`` – domain/specialisation abbreviation
        - ``domain_name`` – human-readable name via *DOMAIN_MAP*
        - ``number`` – numeric identifier
        - ``last_four_digits`` – last four characters of *number*
          (used as default password)

        Returns ``None`` if the string cannot be parsed.

    Examples
    --------
    >>> parse_teacher_id("T-M-SE-CS-1001")
    {'prefix': 'T', 'campus': 'M', 'department': 'SE', ...}
    """
    if not teacher_id or not isinstance(teacher_id, str):
        return None

    match = _TEACHER_ID_RE.match(teacher_id.strip())
    if not match:
        return None

    prefix: str = match.group("prefix").upper()
    campus: str = match.group("campus").upper()
    dept: str = match.group("dept").upper()
    domain_code: str = match.group("domain").upper()
    number: str = match.group("number")

    return {
        "prefix": prefix,
        "campus": campus,
        "department": dept,
        "domain_code": domain_code,
        "domain_name": DOMAIN_MAP.get(domain_code),
        "number": number,
        "last_four_digits": number[-4:] if len(number) >= 4 else number,
    }
