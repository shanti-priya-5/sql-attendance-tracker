import datetime as dt

import pytest
from sqlalchemy import create_engine

from attendance import service
from attendance.db import init_db


@pytest.fixture()
def conn(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path/'t.db'}")
    init_db(engine)
    with engine.begin() as c:
        yield c


def setup_small(conn):
    service.add_student(conn, "1", "A One")
    service.add_student(conn, "2", "B Two")
    service.add_course(conn, "DB1", "Databases")
    service.enrol(conn, "1", "DB1")
    service.enrol(conn, "2", "DB1")
    # A One: 3 present of 4 = 75.0 ; B Two: 1 present of 4 = 25.0
    for i, (a, b) in enumerate([("P", "P"), ("P", "A"), ("P", "A"), ("A", "A")]):
        day = dt.date(2026, 11, 2) + dt.timedelta(days=i)
        service.mark(conn, "1", "DB1", day, a)
        service.mark(conn, "2", "DB1", day, b)


def test_percentages(conn):
    setup_small(conn)
    rows = {r["roll_no"]: float(r["pct"]) for r in service.run_query(conn, "percent_by_student_course")}
    assert rows == {"1": 75.0, "2": 25.0}


def test_defaulters_threshold(conn):
    setup_small(conn)
    rows = service.run_query(conn, "defaulters", threshold=75.0)
    assert [r["roll_no"] for r in rows] == ["2"]          # 75.0 is not < 75.0
    rows = service.run_query(conn, "defaulters", threshold=80.0)
    assert [r["roll_no"] for r in rows] == ["2", "1"]


def test_ranking(conn):
    setup_small(conn)
    rows = service.run_query(conn, "rank_in_course")
    assert [(r["roll_no"], r["course_rank"]) for r in rows] == [("1", 1), ("2", 2)]


def test_daily_summary(conn):
    setup_small(conn)
    rows = service.run_query(conn, "daily_summary")
    assert [(r["present"], r["absent"]) for r in rows] == [(2, 0), (1, 1), (1, 1), (0, 2)]


def test_duplicate_mark_rejected(conn):
    setup_small(conn)
    with pytest.raises(service.AttendanceError):
        service.mark(conn, "1", "DB1", dt.date(2026, 11, 2), "P")


def test_unknown_student_and_bad_status(conn):
    service.add_course(conn, "DB1", "Databases")
    with pytest.raises(service.AttendanceError):
        service.enrol(conn, "999", "DB1")
    service.add_student(conn, "1", "A")
    service.enrol(conn, "1", "DB1")
    with pytest.raises(service.AttendanceError):
        service.mark(conn, "1", "DB1", dt.date(2026, 11, 2), "X")


def test_seed_runs(conn):
    service.seed(conn)
    assert len(service.run_query(conn, "percent_by_student_course")) == 18   # 6 students x 3 courses
