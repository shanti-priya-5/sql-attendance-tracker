# SQL Attendance Tracker

A command-line attendance tracker built on a **relational database**. The same code runs on **PostgreSQL, MySQL and SQLite** (SQLAlchemy). It shows table design, keys and constraints, joins, grouping, `HAVING`, subqueries and a window function.

## Schema
```
students(id PK, roll_no UNIQUE, name)
courses(id PK, code UNIQUE, title)
enrollments(id PK, student_id FK→students, course_id FK→courses, UNIQUE(student_id, course_id))
attendance(id PK, enrollment_id FK→enrollments, class_date, status CHECK 'P'/'A',
           UNIQUE(enrollment_id, class_date), INDEX(class_date))
```
`enrollments` is the link table for the many-to-many relationship between students and courses. Constraints stop duplicate or invalid rows at the database level.

## Reports (`queries.sql`)
| Command | SQL ideas |
|---|---|
| `report` | 3-table `JOIN`, `GROUP BY`, `SUM(CASE WHEN ...)` |
| `defaulters --threshold 75` | `HAVING` filters after grouping |
| `ranking` | subquery + `RANK() OVER (PARTITION BY ...)` |
| `daily` | `GROUP BY` date |

## Run it
```bash
pip install -r requirements.txt
python -m attendance.cli init
python -m attendance.cli seed
python -m attendance.cli report
python -m attendance.cli defaulters --threshold 75
python -m attendance.cli mark 101 CS101 P --date 2026-12-01
pytest
```
Default database is a local SQLite file. To use PostgreSQL or MySQL:
```bash
docker compose up -d
export DATABASE_URL="postgresql+psycopg2://app:app@localhost:5432/attendance"
# or: export DATABASE_URL="mysql+pymysql://app:app@localhost:3306/attendance"
python -m attendance.cli reset && python -m attendance.cli seed && python -m attendance.cli report
```
On Windows PowerShell use `$env:DATABASE_URL="..."`.

## Testing status
The 7 unit tests run on SQLite. The CLI was also run end to end on PostgreSQL 16. The MySQL path uses the same code and standard SQL but has not been run, so run it once yourself before listing MySQL.
