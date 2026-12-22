import config as C
def assessment_summary(exams):
    d = exams.sort_values(["student_id","exam_date","assessment_id"])
    g = d.groupby("student_id").percentage
    s = g.agg(avg_score="mean", highest="max", lowest="min")
    # trend: mean of last two attempts minus mean of first two
    s["trend"] = g.apply(lambda x: x.tail(2).mean() - x.head(2).mean())
    s["failures"] = d.assign(f=d.percentage < C.PASS_MARK).groupby("student_id").f.sum()
    return s
