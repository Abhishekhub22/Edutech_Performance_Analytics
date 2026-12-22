"""Creates SYNTHETIC demo data: dataset/*.csv and database/insert_data.sql."""
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]

def main(seed=42):
    r = np.random.default_rng(seed)
    days = pd.bdate_range(end="2026-12-11", periods=90)
    names = ["Data Analytics","Python Programming","Web Development","Cloud Computing",
             "Cyber Security","Digital Marketing","UI UX Design","Machine Learning"]
    courses = [(i+1, n) for i, n in enumerate(names)]
    modules = [((c-1)*10+m, c, m) for c, _ in courses for m in range(1, 11)]
    students, att, exams, prog = [], [], [], []
    for sid in range(1, 501):
        cid = (sid-1) % 8 + 1
        group = r.choice(3, p=[.3, .45, .25])   # strong, average, struggling
        p_att = np.clip(r.normal([.985,.95,.80][group], [.01,.025,.09][group]), .4, 1)
        base = [87, 77, 62][group]
        inactive = group == 2 and r.random() < .4
        stop = 60 if inactive else 90
        present = r.random(90) < p_att
        present[stop:] = False
        att += [(sid, d.date(), int(p)) for d, p in zip(days, present)]
        done = 10 if group == 0 and r.random() < .15 else int(r.integers(2, 9))
        slope = -18 if r.random() < .15 else r.normal(2, 4)
        tries = min(done+1, 10)
        for m in range(1, tries+1):
            day = days[int((stop-1)*m/tries)].date()
            pct = np.clip(r.normal(base + slope*(m/tries), 7), 20, 100)
            if m <= done: pct = max(pct, 76)   # completed modules were passed
            exams.append((len(exams)+1, sid, (cid-1)*10+m, day, 20, int(round(pct/5))))
        for m in range(1, 11):
            status = "Completed" if m <= done else "In Progress" if m == done+1 else "Locked"
            prog.append((sid, (cid-1)*10+m, status, None if status == "Locked" else days[stop-1].date()))
        state = "Completed" if done == 10 else "Inactive" if inactive else "Active"
        students.append((sid, f"Student {sid:03d}", f"student{sid:03d}@example.com",
                         (days[0]-pd.Timedelta(days=int(r.integers(1,45)))).date(), cid, state))
    tables = {"courses":(courses,"course_id course_name"), "modules":(modules,"module_id course_id module_no"),
        "students":(students,"student_id student_name email enrollment_date course_id learning_status"),
        "attendance":(att,"student_id att_date present"),
        "assessments":(exams,"assessment_id student_id module_id exam_date total_questions correct_answers"),
        "student_progress":(prog,"student_id module_id status last_activity")}
    lit = lambda v: "NULL" if v is None else str(v) if isinstance(v,(int,np.integer)) else f"'{v}'"
    with open(ROOT/"database/insert_data.sql","w") as f:
        f.write("-- SYNTHETIC DEMONSTRATION DATA\nUSE edutech;\n")
        for name,(rows,cols) in tables.items():
            pd.DataFrame(rows, columns=cols.split()).to_csv(ROOT/f"dataset/{name}.csv", index=False)
            for i in range(0, len(rows), 1000):
                values = ",".join("("+",".join(map(lit,x))+")" for x in rows[i:i+1000])
                f.write(f"INSERT INTO {name} ({cols.replace(' ',',')}) VALUES {values};\n")
if __name__ == "__main__": main()
