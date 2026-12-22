import pandas as pd
from attendance_analysis import attendance_summary
from data_cleaning import clean
from student_risk_analysis import classify, risk_level
def test_attendance():
    a = pd.DataFrame({"student_id":[1]*4, "present":[1,1,1,0]})
    assert attendance_summary(a).attendance_pct[1] == 75
def test_cleaning_drops_duplicates_and_missing():
    raw = pd.DataFrame({"course_id":[1,1,2], "course_name":["A","A",None]})
    assert len(clean({"courses":raw})[0]["courses"]) == 1
def test_classification():
    assert classify(98, 90) == "Excellent Performer"
    assert classify(90, 90) == "Attendance Risk"
    assert classify(70, 50) == "Critical Risk"
    assert risk_level(["a","b"]) == "High Risk"
