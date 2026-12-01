-- Reporting queries. Plain SQL that works on PostgreSQL, MySQL 8 and SQLite 3.25+.
-- Each query starts with a "-- name: <id>" line; the CLI loads them by name.

-- name: percent_by_student_course
-- Attendance percentage for every student in every course (JOIN + GROUP BY).
SELECT s.roll_no,
       s.name,
       c.code AS course,
       COUNT(a.id) AS classes,
       SUM(CASE WHEN a.status = 'P' THEN 1 ELSE 0 END) AS present,
       ROUND(100.0 * SUM(CASE WHEN a.status = 'P' THEN 1 ELSE 0 END) / COUNT(a.id), 1) AS pct
FROM enrollments e
JOIN students   s ON s.id = e.student_id
JOIN courses    c ON c.id = e.course_id
JOIN attendance a ON a.enrollment_id = e.id
GROUP BY s.roll_no, s.name, c.code
ORDER BY s.roll_no, c.code;

-- name: defaulters
-- Students below the attendance threshold (HAVING filters AFTER grouping).
SELECT s.roll_no,
       s.name,
       c.code AS course,
       ROUND(100.0 * SUM(CASE WHEN a.status = 'P' THEN 1 ELSE 0 END) / COUNT(a.id), 1) AS pct
FROM enrollments e
JOIN students   s ON s.id = e.student_id
JOIN courses    c ON c.id = e.course_id
JOIN attendance a ON a.enrollment_id = e.id
GROUP BY s.roll_no, s.name, c.code
HAVING 100.0 * SUM(CASE WHEN a.status = 'P' THEN 1 ELSE 0 END) / COUNT(a.id) < :threshold
ORDER BY pct, s.roll_no;

-- name: rank_in_course
-- Rank students inside each course (subquery + window function RANK).
SELECT course, roll_no, name, pct,
       RANK() OVER (PARTITION BY course ORDER BY pct DESC) AS course_rank
FROM (
    SELECT c.code AS course,
           s.roll_no,
           s.name,
           ROUND(100.0 * SUM(CASE WHEN a.status = 'P' THEN 1 ELSE 0 END) / COUNT(a.id), 1) AS pct
    FROM enrollments e
    JOIN students   s ON s.id = e.student_id
    JOIN courses    c ON c.id = e.course_id
    JOIN attendance a ON a.enrollment_id = e.id
    GROUP BY c.code, s.roll_no, s.name
) t
ORDER BY course, course_rank, roll_no;

-- name: daily_summary
-- How many students were present / absent on each date.
SELECT a.class_date,
       SUM(CASE WHEN a.status = 'P' THEN 1 ELSE 0 END) AS present,
       SUM(CASE WHEN a.status = 'A' THEN 1 ELSE 0 END) AS absent
FROM attendance a
GROUP BY a.class_date
ORDER BY a.class_date;
