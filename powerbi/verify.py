import sys; sys.path.insert(0,"../python")
import pandas as pd
from database_connection import get_engine
v = pd.read_sql("SELECT v.*, c.course_name FROM v_student_profile v JOIN courses c USING (course_id)", get_engine()).set_index("student_id").sort_index()
p = pd.read_csv("../reports/student_performance.csv").set_index("student_id").sort_index()
print("students", len(v), "category diffs", (v.performance_category!=p.category).sum(), "risk diffs", (v.risk_category!=p.risk_level).sum())
g = v.groupby("course_name")
t = pd.DataFrame({"n":g.size(),"att":g.attendance_pct.mean(),"done":g.learning_status.apply(lambda s:100*(s=="Completed").mean())}).round(1)
print(t.to_string())
elig = ((v.attendance_pct>=95)&(v.latest_score>=75)).sum()
print("eligible",elig,"att95%",100*(v.attendance_pct>=95).mean(),"academic",v.performance_category.isin(["Academic Risk","Critical Risk"]).sum())
print("High+Critical",v.risk_category.isin(["High Risk","Critical Risk"]).sum(), v.risk_category.value_counts().to_dict())
