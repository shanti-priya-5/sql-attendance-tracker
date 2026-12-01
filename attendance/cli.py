"""Command-line interface.   python -m attendance.cli --help"""
import argparse
import datetime as dt
import sys

from .db import drop_db, get_engine, init_db
from . import service


def print_table(rows):
    if not rows:
        print("(no rows)")
        return
    cols = list(rows[0].keys())
    width = {c: max(len(c), *(len(str(r[c])) for r in rows)) for c in cols}
    print("  ".join(c.ljust(width[c]) for c in cols))
    print("  ".join("-" * width[c] for c in cols))
    for r in rows:
        print("  ".join(str(r[c]).ljust(width[c]) for c in cols))


def build_parser():
    p = argparse.ArgumentParser(prog="attendance", description="Attendance tracker (SQL)")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init", help="create the tables")
    sub.add_parser("reset", help="drop and re-create all tables")
    sub.add_parser("seed", help="insert sample data")
    s = sub.add_parser("add-student"); s.add_argument("roll"); s.add_argument("name")
    c = sub.add_parser("add-course"); c.add_argument("code"); c.add_argument("title")
    e = sub.add_parser("enrol"); e.add_argument("roll"); e.add_argument("course")
    m = sub.add_parser("mark", help="mark one student for one class")
    m.add_argument("roll"); m.add_argument("course")
    m.add_argument("status", help="P or A")
    m.add_argument("--date", default=dt.date.today().isoformat(), help="YYYY-MM-DD")
    sub.add_parser("report", help="attendance % per student per course")
    d = sub.add_parser("defaulters", help="students below a threshold")
    d.add_argument("--threshold", type=float, default=75.0)
    sub.add_parser("ranking", help="rank students within each course")
    sub.add_parser("daily", help="present/absent counts per day")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    engine = get_engine()
    try:
        if args.cmd == "init":
            init_db(engine); print("Tables created.")
        elif args.cmd == "reset":
            drop_db(engine); init_db(engine); print("Database reset.")
        else:
            with engine.begin() as conn:      # one transaction; rolls back on error
                if args.cmd == "seed":
                    service.seed(conn); print("Sample data inserted.")
                elif args.cmd == "add-student":
                    service.add_student(conn, args.roll, args.name); print("Student added.")
                elif args.cmd == "add-course":
                    service.add_course(conn, args.code, args.title); print("Course added.")
                elif args.cmd == "enrol":
                    service.enrol(conn, args.roll, args.course); print("Enrolled.")
                elif args.cmd == "mark":
                    service.mark(conn, args.roll, args.course,
                                 dt.date.fromisoformat(args.date), args.status)
                    print("Attendance recorded.")
                elif args.cmd == "report":
                    print_table(service.run_query(conn, "percent_by_student_course"))
                elif args.cmd == "defaulters":
                    print_table(service.run_query(conn, "defaulters", threshold=args.threshold))
                elif args.cmd == "ranking":
                    print_table(service.run_query(conn, "rank_in_course"))
                elif args.cmd == "daily":
                    print_table(service.run_query(conn, "daily_summary"))
    except service.AttendanceError as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
