def attendance_summary(att):
    g = att.groupby("student_id").present.agg(working_days="count", present_days="sum")
    g["absent_days"] = g.working_days - g.present_days
    g["attendance_pct"] = 100*g.present_days/g.working_days
    return g
def monthly_attendance(att):
    return att.groupby(att.att_date.dt.strftime("%Y-%m")).present.mean()*100
