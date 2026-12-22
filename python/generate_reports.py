import argparse
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, seaborn as sns
from database_connection import ROOT, load_tables, get_engine
from data_cleaning import clean
from attendance_analysis import attendance_summary, monthly_attendance
from assessment_analysis import assessment_summary
from student_risk_analysis import build_profile
from roadmap_engine import roadmap, apply_unlocks

def save(name, title):
    plt.title(title + " (synthetic data)"); plt.tight_layout()
    plt.savefig(ROOT/f"reports/visualizations/{name}.png", dpi=120); plt.close()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", choices=["mysql","csv"], default="mysql")
    ap.add_argument("--apply", action="store_true", help="write unlocks to MySQL")
    a = ap.parse_args()
    t, quality = clean(load_tables(a.source))
    att, exams = attendance_summary(t["attendance"]), t["assessments"]
    df = build_profile(t, att, assessment_summary(exams))
    road = roadmap(t, att)
    out = ROOT/"reports"; (out/"visualizations").mkdir(parents=True, exist_ok=True)
    quality.to_csv(out/"data_quality.csv", index=False)
    df.to_csv(out/"student_performance.csv"); road.to_csv(out/"roadmap.csv", index=False)

    course = df.groupby("course_name").agg(students=("email","size"), score=("avg_score","mean"),
        attendance=("attendance_pct","mean"), dropoff=("learning_status", lambda s: 100*(s=="Inactive").mean()),
        completion=("learning_status", lambda s: 100*(s=="Completed").mean()))
    course.to_csv(out/"course_summary.csv")
    m = exams.merge(t["modules"], on="module_id").merge(t["courses"], on="course_id")
    fail = m.assign(f=m.percentage<75).groupby(["course_name","module_no"]).f.mean()*100
    monthly = monthly_attendance(t["attendance"])
    scores = exams.groupby(exams.exam_date.dt.strftime("%Y-%m")).percentage.mean()
    urgent = df[df.risk_level=="Critical Risk"]
    insights = [
      f"Highest average score: {course.score.idxmax()} ({course.score.max():.1f}%).",
      f"Lowest average score: {course.score.idxmin()} ({course.score.min():.1f}%).",
      f"Highest drop-off (Inactive): {course.dropoff.idxmax()} ({course.dropoff.max():.1f}%).",
      f"{100*(df.attendance_pct<95).mean():.1f}% of students miss the 95% attendance rule.",
      f"{len(urgent)} students are Critical Risk (IDs in student_performance.csv).",
      f"Attendance vs score correlation: r = {df.attendance_pct.corr(df.avg_score):.2f} (association, not cause).",
      f"Highest module failure rate: {fail.idxmax()[0]}, module {fail.idxmax()[1]} ({fail.max():.1f}%).",
      f"{int((df.trend<=-10).sum())} students show a score decline of 10+ points.",
      f"Completion rate: {100*(df.learning_status=='Completed').mean():.1f}%; drop-off rate: {100*(df.learning_status=='Inactive').mean():.1f}%.",
      f"{int(road.unlock_next.sum())} of {len(road)} in-progress students qualify to unlock now.",
      f"Monthly attendance ranged from {monthly.min():.1f}% to {monthly.max():.1f}%."]
    (out/"analytical_insights.md").write_text("# Insights (SYNTHETIC demonstration data)\n\n" +
        "\n".join(f"{i}. {x}" for i,x in enumerate(insights,1)) + "\n")

    sns.histplot(df.attendance_pct, bins=25); save("attendance_distribution","Attendance distribution")
    sns.histplot(exams.percentage, bins=16); save("score_distribution","MCQ score distribution")
    course.score.sort_values().plot.barh(); save("course_performance","Average score by course")
    df.risk_level.value_counts().plot.bar(); save("risk_distribution","Student risk levels")
    sns.scatterplot(data=df, x="attendance_pct", y="avg_score"); save("attendance_vs_score","Attendance vs score")
    scores.plot(marker="o"); save("monthly_performance","Monthly average score")
    if a.apply and a.source == "mysql": apply_unlocks(get_engine(), road)
    print("\n".join(insights)); print(quality.to_string(index=False))
if __name__ == "__main__": main()
