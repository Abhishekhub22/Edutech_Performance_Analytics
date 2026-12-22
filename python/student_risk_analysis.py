import pandas as pd, config as C

def classify(att, avg):
    if att < C.ATTENDANCE_RISK and avg < C.CRITICAL_SCORE: return "Critical Risk"
    if avg < C.PASS_MARK: return "Academic Risk"
    if att < C.ATTENDANCE_MIN: return "Attendance Risk"
    if avg >= C.EXCELLENT: return "Excellent Performer"
    return "Good Performer" if avg >= C.GOOD else "Needs Improvement"

def risk_reasons(r):
    checks = [(r.attendance_pct < C.ATTENDANCE_RISK, "Low attendance"),
              (r.trend <= -C.DECLINE_POINTS, "Declining scores"),
              (r.idle_days > C.INACTIVE_DAYS and r.completed < 10, "Inactive progress"),
              (r.failures >= C.REPEAT_FAILS, "Repeated failures"),
              (r.completed < 3, "Few modules completed")]
    return [text for hit, text in checks if hit]

def risk_level(reasons):
    return ["Low Risk","Medium Risk","High Risk","Critical Risk"][min(len(reasons), 3)]

def build_profile(t, att, exam):
    p = t["student_progress"]
    as_of = t["attendance"].att_date.max()
    df = t["students"].merge(t["courses"], on="course_id").set_index("student_id").join([att, exam])
    df["completed"] = p[p.status == "Completed"].groupby("student_id").size()
    df["completed"] = df.completed.fillna(0)
    df["idle_days"] = (as_of - p.groupby("student_id").last_activity.max()).dt.days
    df["category"] = [classify(a, s) for a, s in zip(df.attendance_pct, df.avg_score)]
    reasons = [risk_reasons(r) for r in df.itertuples()]
    df["risk_level"] = [risk_level(x) for x in reasons]
    df["risk_reasons"] = ["; ".join(x) for x in reasons]
    return df
