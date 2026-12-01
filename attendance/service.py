"""Small functions that read and write the database. The CLI and the tests call these."""
import datetime as dt
import random
from pathlib import Path

from sqlalchemy import insert, select, text
from sqlalchemy.exc import IntegrityError

from .db import attendance, courses, enrollments, students

QUERY_FILE = Path(__file__).resolve().parent.parent / "queries.sql"


class AttendanceError(Exception):
    """Raised for problems the user can fix (unknown roll number, duplicate mark, ...)."""


def load_query(name: str) -> str:
    """Return the SQL text of the query named `-- name: <name>` in queries.sql."""
    blocks = QUERY_FILE.read_text().split("-- name: ")[1:]
    for block in blocks:
        first, _, body = block.partition("\n")
        if first.strip() == name:
            return body.strip()
    raise KeyError(name)


def run_query(conn, name: str, **params):
    return conn.execute(text(load_query(name)), params).mappings().all()


def add_student(conn, roll_no: str, name: str) -> None:
    try:
        conn.execute(insert(students).values(roll_no=roll_no, name=name))
    except IntegrityError:
        raise AttendanceError(f"Student with roll number {roll_no} already exists")


def add_course(conn, code: str, title: str) -> None:
    try:
        conn.execute(insert(courses).values(code=code, title=title))
    except IntegrityError:
        raise AttendanceError(f"Course {code} already exists")


def _id_of(conn, table, column, value, label):
    row = conn.execute(select(table.c.id).where(column == value)).first()
    if row is None:
        raise AttendanceError(f"Unknown {label}: {value}")
    return row[0]


def enrol(conn, roll_no: str, course_code: str) -> None:
    sid = _id_of(conn, students, students.c.roll_no, roll_no, "roll number")
    cid = _id_of(conn, courses, courses.c.code, course_code, "course")
    try:
        conn.execute(insert(enrollments).values(student_id=sid, course_id=cid))
    except IntegrityError:
        raise AttendanceError(f"{roll_no} is already enrolled in {course_code}")


def mark(conn, roll_no: str, course_code: str, day: dt.date, status: str) -> None:
    status = status.upper()
    if status not in ("P", "A"):
        raise AttendanceError("Status must be P (present) or A (absent)")
    sid = _id_of(conn, students, students.c.roll_no, roll_no, "roll number")
    cid = _id_of(conn, courses, courses.c.code, course_code, "course")
    eid = conn.execute(
        select(enrollments.c.id).where(
            enrollments.c.student_id == sid, enrollments.c.course_id == cid
        )
    ).first()
    if eid is None:
        raise AttendanceError(f"{roll_no} is not enrolled in {course_code}")
    try:
        conn.execute(
            insert(attendance).values(enrollment_id=eid[0], class_date=day, status=status)
        )
    except IntegrityError:
        raise AttendanceError(f"{roll_no} is already marked for {course_code} on {day}")


def seed(conn, days: int = 10, seed_value: int = 42) -> None:
    """Insert sample students, courses, enrolments and random-but-repeatable attendance."""
    rng = random.Random(seed_value)
    people = [("101", "Asha Kumari"), ("102", "Rohan Das"), ("103", "Meera Singh"),
              ("104", "Imran Ansari"), ("105", "Priya Sharma"), ("106", "Vikram Oraon")]
    subjects = [("CS101", "Programming in C"), ("CS102", "Database Systems"),
                ("MA101", "Discrete Mathematics")]
    for roll, name in people:
        add_student(conn, roll, name)
    for code, title in subjects:
        add_course(conn, code, title)
    for roll, _ in people:
        for code, _ in subjects:
            enrol(conn, roll, code)
    start = dt.date(2026, 11, 2)
    # each student gets their own attendance habit between 55% and 95%
    habit = {roll: rng.uniform(0.55, 0.95) for roll, _ in people}
    for d in range(days):
        day = start + dt.timedelta(days=d)
        if day.weekday() >= 5:      # skip Saturday and Sunday
            continue
        for roll, _ in people:
            for code, _ in subjects:
                mark(conn, roll, code, day, "P" if rng.random() < habit[roll] else "A")
