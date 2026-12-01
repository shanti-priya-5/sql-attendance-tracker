# Be ready to explain (SQL project)

**Why four tables?** Students and courses are many-to-many, so `enrollments` links them. `attendance` records one row per enrolment per day. This avoids repeating names and course titles (normalisation).

**Primary key vs foreign key?** A primary key uniquely identifies a row. A foreign key points to another table's primary key and the database refuses values that don't exist.

**What do the constraints do?** `UNIQUE(enrollment_id, class_date)` stops marking someone twice in a day. `CHECK status IN ('P','A')` blocks bad values. Both are tested.

**WHERE vs HAVING?** `WHERE` filters rows before grouping, `HAVING` filters groups after aggregation. The defaulters query needs `HAVING` because the percentage only exists after `GROUP BY`.

**How is the percentage computed?** `SUM(CASE WHEN status='P' THEN 1 ELSE 0 END)` counts presents, divided by `COUNT(*)`, times 100.0 (the `.0` avoids integer division).

**What does `RANK() OVER (PARTITION BY course ORDER BY pct DESC)` do?** Numbers rows inside each course without collapsing them like GROUP BY. Equal percentages get the same rank.

**Why an index on `class_date`?** Daily reports filter and group by date; an index speeds that lookup at the cost of slightly slower inserts.

**What is a transaction here?** `engine.begin()` wraps each command; if an error occurs it rolls back, so no half-written data.

**Why SQLAlchemy?** It lets one codebase target PostgreSQL, MySQL and SQLite and uses parameters (`:threshold`), which prevents SQL injection.

**Honest limits:** no web UI, no login, sample data is random.
