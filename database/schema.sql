-- SYNTHETIC DEMONSTRATION DATABASE. Drops and recreates `edutech`.
DROP DATABASE IF EXISTS edutech;
CREATE DATABASE edutech;
USE edutech;
CREATE TABLE courses (course_id INT PRIMARY KEY, course_name VARCHAR(80) NOT NULL UNIQUE);
CREATE TABLE modules (module_id INT PRIMARY KEY, course_id INT NOT NULL, module_no TINYINT NOT NULL,
  UNIQUE (course_id, module_no), FOREIGN KEY (course_id) REFERENCES courses(course_id));
CREATE TABLE students (student_id INT PRIMARY KEY, student_name VARCHAR(80) NOT NULL,
  email VARCHAR(120) NOT NULL UNIQUE, enrollment_date DATE NOT NULL, course_id INT NOT NULL,
  learning_status ENUM('Active','Inactive','Completed') NOT NULL,
  FOREIGN KEY (course_id) REFERENCES courses(course_id));
CREATE TABLE attendance (student_id INT, att_date DATE, present BOOLEAN NOT NULL,
  PRIMARY KEY (student_id, att_date), INDEX (att_date),
  FOREIGN KEY (student_id) REFERENCES students(student_id));
CREATE TABLE assessments (assessment_id INT PRIMARY KEY, student_id INT NOT NULL, module_id INT NOT NULL,
  exam_date DATE NOT NULL, total_questions INT NOT NULL CHECK (total_questions > 0),
  correct_answers INT NOT NULL CHECK (correct_answers >= 0),
  incorrect_answers INT AS (total_questions - correct_answers),
  score INT AS (correct_answers),
  percentage DECIMAL(5,2) AS (100 * correct_answers / total_questions),
  CHECK (correct_answers <= total_questions), INDEX (student_id, exam_date),
  FOREIGN KEY (student_id) REFERENCES students(student_id),
  FOREIGN KEY (module_id) REFERENCES modules(module_id));
CREATE TABLE student_progress (student_id INT, module_id INT,
  status ENUM('Completed','In Progress','Locked') NOT NULL, last_activity DATE NULL,
  PRIMARY KEY (student_id, module_id),
  FOREIGN KEY (student_id) REFERENCES students(student_id),
  FOREIGN KEY (module_id) REFERENCES modules(module_id));
