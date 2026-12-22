# Power BI build guide (synthetic data)

## 1. Prepare
1. Load the views: `mysql -u root -p < powerbi\powerbi_views.sql`
2. Install Power BI Desktop and MySQL Connector/NET, then restart Power BI.
3. Get data > MySQL database. Server `localhost`, database `edutech`; choose **Database** sign-in with the `edutech` user. If asked about an unencrypted connection, accept it (local only).

## 2. Power Query (transformations)
Create the six queries in power_query.m, then Close & Apply. They remove duplicate keys, drop rows missing keys, set data and date types, and reject impossible scores.

## 3. Model (all one-to-many, single direction)
| One side | Many side |
|---|---|
| Course[course_id] | Student[course_id] |
| Student[student_id] | Attendance, Assessments, Progress |
| Module[module_id] | Assessments, Progress |
| Calendar[Date] | Attendance[att_date], Assessments[exam_date] |

Delete any other auto-created relationship. Do not link Course to Module (it creates two filter paths). Assessment_ID is the fact table's key and needs no relationship. Mark Calendar as a date table and sort Month by MonthSort. Then add measures.dax and import theme.json (View > Themes).

## 4. Pages
| Page | Cards | Visuals (fields) |
|---|---|---|
| Executive Overview | Total Students, Active Students, Attendance Percentage, Average MCQ Score, Course Completion Rate, Students At Risk | Column: course_name x Total Students. Line: Student[enrollment_date] x Total Students. Column: Attendance Band. Bar: performance_category. Bar: course_name x Course Completion Rate |
| Attendance | Attendance Percentage, Attendance Eligible % | Line: Month x Attendance Percentage. Bar: course_name. Donut: Present Days, Absent Days. Table: students with visual filter attendance_pct < 95. Column: Attendance Band |
| Academic | Average MCQ Score, Highest Score, Lowest Score | Bar: course_name x score. Matrix: course_name, module_no x score and Failure Rate. Top N (10) and Bottom N tables. Column: Assessments[percentage]. Line: Month x score |
| Risk | High Risk Students, Critical Risk Students | Scatter: attendance_pct x avg_score, Details = student_id. Stacked bar: course_name, legend risk_category. Table: student_id, student_name, attendance_pct, latest_score, risk_category, recommended_action, filtered to High and Critical |
| Roadmap | Completed, Pending, Locked Modules; Eligible Students; Reassessment Students | Stacked bar: course_name x module counts by status. Column: Student[completed] x Total Students. Table: student, latest_score, recommended_action |

## 5. Interactivity
- Slicers: course_name, student_name, Calendar[Date] (Between), risk_category, performance_category. Use View > Sync slicers.
- Drill-through: add a "Student Detail" page and drop Student[student_id] into its Drill through well.
- Tooltip: new page, Page information > Allow use as tooltip; add attendance and score cards; select it in a chart's Tooltip settings.
- Cross-filtering is on by default. Conditional formatting: risk_category and attendance_pct cell colour (red below 85, amber below 95).

## KPI definitions and limits
- Course Completion Rate = students who finished the course / enrolled (matches Python). Module Completion Rate is the brief's row-based formula.
- Students At Risk = High + Critical risk level. The "Critical Risk" performance category is a different rule.
- The date slicer changes attendance and score measures, not Student columns (category, risk, eligibility), which are as of the latest data.
- Risk rules exist in Python (config.py) and powerbi_views.sql. Change both together.
