import pandas as pd
KEYS = {"courses":["course_id"],"modules":["module_id"],"students":["student_id"],
        "attendance":["student_id","att_date"],"assessments":["assessment_id"],
        "student_progress":["student_id","module_id"]}

def clean(tables):
    """Return (cleaned tables, data quality report)."""
    out, report = {}, []
    for name, df in tables.items():
        required = [c for c in df.columns if c != "last_activity"]
        missing = int(df[required].isna().any(axis=1).sum())
        d = df.dropna(subset=required)
        dupes = int(d.duplicated(KEYS[name]).sum())
        d = d.drop_duplicates(KEYS[name]).copy()
        for col in ["enrollment_date","att_date","exam_date","last_activity"]:
            if col in d: d[col] = pd.to_datetime(d[col])
        invalid = 0
        if name == "assessments":
            ok = (d.total_questions > 0) & d.correct_answers.between(0, d.total_questions)
            invalid = int((~ok).sum()); d = d[ok].copy()
            d["percentage"] = 100*d.correct_answers/d.total_questions
        out[name] = d
        report.append({"table":name,"missing_rows":missing,"duplicates":dupes,"invalid":invalid,"clean_rows":len(d)})
    return out, pd.DataFrame(report)
