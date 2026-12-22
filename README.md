# Edutech Performance Analytics

An education analytics project: MySQL database, Python analytics, an Excel dashboard and a five-page Power BI dashboard.

> **All data is synthetic demonstration data** (500 students, 8 courses, 80 modules, 45,000 attendance records, 3,087 assessments). No real students are represented.

## Problem statement
Training institutes need to see which students are attending, passing and progressing, and which are at risk of dropping out, without checking spreadsheets by hand.

## Business objectives
- Monitor attendance and assessment performance by student, course and module.
- Decide automatically who may unlock the next module.
- Flag students who need intervention, with the reasons.

## Technology stack
Python (Pandas, NumPy, Matplotlib, Seaborn), MySQL 8, SQL, Microsoft Excel, Power BI Desktop, Git.

## Architecture
`Python data generator -> MySQL -> Pandas analysis -> CSV, charts, insights -> Excel and Power BI`

Power BI reads MySQL directly. A SQL view (`v_student_profile`) holds the same rules as the Python code, and I checked that both give identical categories and risk levels for all 500 students.

## Project structure
```
database/    schema.sql, insert_data.sql, views.sql, analysis_queries.sql
dataset/     six synthetic CSV files
python/      generate_data, database_connection, data_cleaning, attendance_analysis,
             assessment_analysis, student_risk_analysis, roadmap_engine, generate_reports, config
excel/       student_performance_dashboard.xlsx, build_excel.py
powerbi/     Edutech_Performance_Dashboard.pbix, power_query.m, measures.dax,
             powerbi_views.sql, theme.json, BUILD_GUIDE.md, insights.md
reports/     analytical_insights.md, visualizations/ (six charts)
tests/       test_analytics.py, test_roadmap.py
screenshots/ dashboard pages
```

## Database schema
Six tables with primary and foreign keys: `courses`, `modules`, `students`, `attendance`, `assessments`, `student_progress`. Incorrect answers, score and percentage are generated columns, so they cannot go out of sync. Indexes cover attendance dates and student/exam lookups. Views: `v_attendance`, `v_assessments`, `v_module`, `v_student_profile`.

## Setup (Python 3.10+, MySQL 8)
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt cryptography
python python/generate_data.py
mysql -u root -p < database/schema.sql
mysql -u root -p < database/insert_data.sql
mysql -u root -p < database/views.sql
mysql -u root -p < powerbi/powerbi_views.sql
mysql -u root -p -e "CREATE USER 'edutech'@'localhost' IDENTIFIED BY 'change_me'; GRANT SELECT,UPDATE ON edutech.* TO 'edutech'@'localhost';"
copy .env.example .env      (then edit DB_PASSWORD)
python python/generate_reports.py
python -m pytest
```
Use `--source csv` to run without MySQL. `--apply` writes module unlocks back to the database. For Power BI, install MySQL Connector/NET 8.0.x and follow `powerbi/BUILD_GUIDE.md`.

## Analytical methodology
- **Data cleaning:** removes duplicate keys, drops rows missing keys, rejects impossible scores. The synthetic data was clean, so the cleaning is tested with deliberately dirty sample data.
- **Unlock rule:** a student may start the next module only if overall attendance is at least 95% and the latest score on the current module is at least 75%. Otherwise the failed condition and a recommended action are shown.
- **Performance categories:** Excellent, Good, Needs Improvement, Attendance Risk, Academic Risk, Critical Risk (thresholds in `python/config.py`).
- **Risk level:** counts five warning signs (attendance below 85%, score drop of 10+ points, inactivity over 21 days, 3+ failed assessments, fewer than 3 modules completed): 0 Low, 1 Medium, 2 High, 3 or more Critical. **These are rules, not machine-learning predictions.**

## KPI definitions
| KPI | Definition |
|---|---|
| Total Enrolled | Students in the database |
| Active Students | Learning status "Active" |
| Average Attendance | Present days / working days, as a percentage |
| Average MCQ Score | Mean of each student's average assessment percentage |
| Students at Risk | High Risk + Critical Risk levels |
| Course Completion Rate | Students who finished the course / enrolled |
| Drop-off Rate | Inactive students / enrolled |

## Results (synthetic data)
| KPI | Value |
|---|---|
| Total students | 500 |
| Active students | 437 |
| Average attendance | 90.28% |
| Average MCQ score | 79.28 |
| Students at risk | 66 |
| Course completion rate | 4.4% |
| Drop-off rate | 8.2% |

Sample insights:
- 44.8% of students miss the 95% attendance rule.
- 205 of 478 in-progress students are eligible to unlock their next module.
- Attendance and scores are associated (r = 0.57); this shows association, not cause.
- The highest module failure rate is UI UX Design module 9, at 50%.

The Excel dashboard has a **Reconciliation** sheet that compares its KPIs with the database results.

## Screenshots
![Executive Overview](screenshots/executive_overview.png)
![Attendance](screenshots/attendance.png)
![Academic](screenshots/academic.png)
![Risk](screenshots/risk.png)
![Roadmap](screenshots/roadmap.png)

## Known limitations
- Data is synthetic, and some patterns (such as lower attendance in later months) come from how it was generated.
- The Excel dashboard reads a CSV export of the database results, not a live connection.
- Risk rules exist in both Python and SQL, so a change must be made in both.
- Not built: a Flask web dashboard, Node.js backend and IndexedDB offline mode (listed as optional in the original plan).

## Future improvements
Flask dashboard, real institute data, scheduled refresh, one shared rules file, and a trained model to compare against the rule-based risk levels.
