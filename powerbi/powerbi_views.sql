USE edutech;
CREATE OR REPLACE VIEW v_student_profile AS
WITH att AS (SELECT student_id, 100*SUM(present)/COUNT(*) attendance_pct FROM attendance GROUP BY student_id),
x AS (SELECT student_id, percentage,
  ROW_NUMBER() OVER (PARTITION BY student_id ORDER BY exam_date, assessment_id) a,
  ROW_NUMBER() OVER (PARTITION BY student_id ORDER BY exam_date DESC, assessment_id DESC) d FROM assessments),
ex AS (SELECT student_id, AVG(percentage) avg_score, SUM(percentage<75) failures,
  AVG(CASE WHEN d<=2 THEN percentage END)-AVG(CASE WHEN a<=2 THEN percentage END) trend FROM x GROUP BY student_id),
pr AS (SELECT student_id, SUM(status='Completed') completed, MAX(last_activity) last_seen FROM student_progress GROUP BY student_id),
cur AS (SELECT p.student_id, (SELECT a.percentage FROM assessments a WHERE a.student_id=p.student_id AND a.module_id=p.module_id
  ORDER BY a.exam_date DESC, a.assessment_id DESC LIMIT 1) latest_score FROM student_progress p WHERE p.status='In Progress'),
b AS (SELECT s.*, att.attendance_pct, ex.avg_score, ex.failures, ex.trend, pr.completed, cur.latest_score,
  DATEDIFF((SELECT MAX(att_date) FROM attendance), pr.last_seen) idle_days
  FROM students s JOIN att USING (student_id) JOIN ex USING (student_id) JOIN pr USING (student_id)
  LEFT JOIN cur USING (student_id)),
f AS (SELECT b.*, (attendance_pct<85) + (trend<=-10) + (idle_days>21 AND completed<10) + (failures>=3) + (completed<3) signals FROM b)
SELECT student_id, student_name, email, enrollment_date, course_id, learning_status,
  attendance_pct, avg_score, latest_score, completed,
  CASE WHEN attendance_pct<85 AND avg_score<65 THEN 'Critical Risk' WHEN avg_score<75 THEN 'Academic Risk'
    WHEN attendance_pct<95 THEN 'Attendance Risk' WHEN avg_score>=85 THEN 'Excellent Performer'
    WHEN avg_score>=80 THEN 'Good Performer' ELSE 'Needs Improvement' END performance_category,
  ELT(LEAST(signals,3)+1,'Low Risk','Medium Risk','High Risk','Critical Risk') risk_category,
  CASE WHEN learning_status='Completed' THEN 'Course complete'
    WHEN attendance_pct<95 AND COALESCE(latest_score,0)<75 THEN 'Improve attendance and take/retake assessment'
    WHEN attendance_pct<95 THEN 'Improve attendance' WHEN latest_score IS NULL THEN 'Take module test'
    WHEN latest_score<75 THEN 'Retake assessment' ELSE 'Unlock next module' END recommended_action
FROM f;
CREATE OR REPLACE VIEW v_module AS SELECT m.module_id, m.module_no, c.course_name,
  CONCAT(c.course_name,' M',LPAD(m.module_no,2,'0')) module_label FROM modules m JOIN courses c USING (course_id);
