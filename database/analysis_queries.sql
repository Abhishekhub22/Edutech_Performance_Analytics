USE edutech;
-- Course-wise attendance
SELECT c.course_name, ROUND(AVG(v.attendance_pct),2) avg_attendance FROM v_attendance v
JOIN students s USING (student_id) JOIN courses c USING (course_id) GROUP BY c.course_name ORDER BY 2 DESC;
-- Monthly attendance trend
SELECT DATE_FORMAT(att_date,'%Y-%m') month, ROUND(100*AVG(present),2) pct FROM attendance GROUP BY month ORDER BY month;
-- Below the 95% eligibility threshold
SELECT * FROM v_attendance WHERE attendance_pct < 95 ORDER BY attendance_pct;
-- Module-wise average, high, low, failure rate
SELECT course_id, module_no, ROUND(AVG(percentage),2) avg_pct, MAX(percentage) high, MIN(percentage) low,
  ROUND(100*AVG(percentage<75),2) fail_pct FROM v_assessments GROUP BY course_id, module_no ORDER BY fail_pct DESC;
-- Student ranking within course
SELECT course_id, student_id, ROUND(AVG(percentage),2) avg_pct,
  RANK() OVER (PARTITION BY course_id ORDER BY AVG(percentage) DESC) course_rank
FROM v_assessments GROUP BY course_id, student_id;
