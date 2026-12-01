"""Database layer: connection + table definitions.

The same code runs on SQLite (default), PostgreSQL and MySQL.
Pick the database with the DATABASE_URL environment variable.
"""
import os
from sqlalchemy import (
    CheckConstraint, Column, Date, ForeignKey, Index, Integer, MetaData,
    String, Table, UniqueConstraint, create_engine,
)

DEFAULT_URL = "sqlite:///attendance.db"


def get_engine(url: str | None = None):
    return create_engine(url or os.environ.get("DATABASE_URL", DEFAULT_URL))


metadata = MetaData()

students = Table(
    "students", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("roll_no", String(20), nullable=False, unique=True),
    Column("name", String(100), nullable=False),
)

courses = Table(
    "courses", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("code", String(20), nullable=False, unique=True),
    Column("title", String(100), nullable=False),
)

# Many-to-many link: one student takes many courses, one course has many students.
enrollments = Table(
    "enrollments", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("student_id", Integer, ForeignKey("students.id"), nullable=False),
    Column("course_id", Integer, ForeignKey("courses.id"), nullable=False),
    UniqueConstraint("student_id", "course_id", name="uq_enrollment"),
)

attendance = Table(
    "attendance", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("enrollment_id", Integer, ForeignKey("enrollments.id"), nullable=False),
    Column("class_date", Date, nullable=False),
    Column("status", String(1), nullable=False),  # 'P' = present, 'A' = absent
    CheckConstraint("status IN ('P', 'A')", name="ck_status"),
    # A student can only be marked once per course per day
    UniqueConstraint("enrollment_id", "class_date", name="uq_attendance_day"),
)

# Reports filter and group by date, so index it
Index("ix_attendance_date", attendance.c.class_date)


def init_db(engine):
    metadata.create_all(engine)


def drop_db(engine):
    metadata.drop_all(engine)
