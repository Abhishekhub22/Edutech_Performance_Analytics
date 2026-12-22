USE edutech;
CREATE OR REPLACE VIEW v_attendance AS SELECT student_id, COUNT(*) working_days, SUM(present) present_days,
  COUNT(*)-SUM(present) absent_days, ROUND(100*AVG(present),2) attendance_pct FROM attendance GROUP BY student_id;
CREATE OR REPLACE VIEW v_assessments AS SELECT a.*, m.course_id, m.module_no FROM assessments a JOIN modules m USING (module_id);
