import pandas as pd, config as C

def evaluate(att_pct, score):
    """score is the latest result for the current module, or None."""
    why = []
    if att_pct < C.ATTENDANCE_MIN: why.append(f"Attendance {att_pct:.1f}% < {C.ATTENDANCE_MIN}%: improve attendance")
    if score is None or pd.isna(score): why.append("No assessment yet: take the module test")
    elif score < C.PASS_MARK: why.append(f"Score {score:.0f}% < {C.PASS_MARK}%: retake assessment")
    return not why, "; ".join(why) or "Eligible"

def roadmap(t, att):
    p = t["student_progress"]
    cur = p[p.status == "In Progress"].merge(t["modules"], on="module_id")
    latest = t["assessments"].sort_values(["exam_date","assessment_id"]).groupby(["student_id","module_id"]).percentage.last()
    rows = []
    for r in cur.itertuples():
        ok, why = evaluate(att.attendance_pct[r.student_id], latest.get((r.student_id, r.module_id)))
        rows.append((r.student_id, r.module_id, r.module_no, ok, why))
    return pd.DataFrame(rows, columns=["student_id","module_id","module_no","unlock_next","reason"])

def apply_unlocks(engine, result):
    """Persist eligible unlocks in one transaction."""
    from sqlalchemy import text
    with engine.begin() as con:
        for r in result[result.unlock_next].itertuples():
            key = {"s": int(r.student_id), "m": int(r.module_id)}
            con.execute(text("UPDATE student_progress SET status='Completed' WHERE student_id=:s AND module_id=:m"), key)
            if r.module_no < 10:
                con.execute(text("UPDATE student_progress SET status='In Progress' WHERE student_id=:s AND module_id=:m+1"), key)
            else:
                con.execute(text("UPDATE students SET learning_status='Completed' WHERE student_id=:s"), key)
