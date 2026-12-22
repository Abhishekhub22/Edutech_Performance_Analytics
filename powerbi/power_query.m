// One blank query per block: Home > Get data > Blank query > Advanced Editor. Name it as shown.

// Query: Student
let S = MySQL.Database("localhost", "edutech"),
    D = S{[Schema="edutech", Item="v_student_profile"]}[Data],
    U = Table.Distinct(D, {"student_id"}),
    C = Table.SelectRows(U, each [student_id] <> null and [course_id] <> null),
    T = Table.TransformColumnTypes(C, {{"student_id", Int64.Type}, {"course_id", Int64.Type}, {"enrollment_date", type date},
        {"attendance_pct", type number}, {"avg_score", type number}, {"latest_score", type number}, {"completed", Int64.Type}})
in T

// Query: Course
let S = MySQL.Database("localhost", "edutech"),
    D = S{[Schema="edutech", Item="courses"]}[Data],
    T = Table.TransformColumnTypes(Table.Distinct(D, {"course_id"}), {{"course_id", Int64.Type}, {"course_name", type text}})
in T

// Query: Module
let S = MySQL.Database("localhost", "edutech"),
    D = S{[Schema="edutech", Item="v_module"]}[Data],
    T = Table.TransformColumnTypes(Table.Distinct(D, {"module_id"}), {{"module_id", Int64.Type}, {"module_no", Int64.Type}})
in T

// Query: Attendance
let S = MySQL.Database("localhost", "edutech"),
    D = S{[Schema="edutech", Item="attendance"]}[Data],
    K = Table.SelectColumns(D, {"student_id", "att_date", "present"}),
    C = Table.SelectRows(K, each [student_id] <> null and [att_date] <> null and [present] <> null),
    T = Table.TransformColumnTypes(Table.Distinct(C, {"student_id", "att_date"}),
        {{"student_id", Int64.Type}, {"att_date", type date}, {"present", Int64.Type}})
in T

// Query: Assessments
let S = MySQL.Database("localhost", "edutech"),
    D = S{[Schema="edutech", Item="assessments"]}[Data],
    K = Table.SelectColumns(D, {"assessment_id", "student_id", "module_id", "exam_date", "total_questions", "correct_answers", "percentage"}),
    C = Table.SelectRows(K, each [total_questions] > 0 and [correct_answers] >= 0 and [correct_answers] <= [total_questions]),
    T = Table.TransformColumnTypes(Table.Distinct(C, {"assessment_id"}), {{"student_id", Int64.Type},
        {"module_id", Int64.Type}, {"exam_date", type date}, {"percentage", type number}})
in T

// Query: Progress
let S = MySQL.Database("localhost", "edutech"),
    D = S{[Schema="edutech", Item="student_progress"]}[Data],
    K = Table.SelectColumns(D, {"student_id", "module_id", "status", "last_activity"}),
    T = Table.TransformColumnTypes(Table.Distinct(K, {"student_id", "module_id"}),
        {{"student_id", Int64.Type}, {"module_id", Int64.Type}, {"last_activity", type date}})
in T
