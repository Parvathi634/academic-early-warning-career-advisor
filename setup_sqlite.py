import sqlite3
import random

conn = sqlite3.connect("academic_advisor.db")
cursor = conn.cursor()

cursor.executescript("""
DROP TABLE IF EXISTS Placement_Records;
DROP TABLE IF EXISTS Exam_Scores;
DROP TABLE IF EXISTS Attendance;
DROP TABLE IF EXISTS Courses;
DROP TABLE IF EXISTS Students;
DROP VIEW IF EXISTS StudentGPATrend;

CREATE TABLE Students (
    student_id INTEGER PRIMARY KEY,
    name TEXT,
    department TEXT,
    batch_year INTEGER
);

CREATE TABLE Courses (
    course_id TEXT PRIMARY KEY,
    course_name TEXT,
    semester INTEGER,
    credits INTEGER,
    is_elective INTEGER
);

CREATE TABLE Attendance (
    attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    course_id TEXT,
    attendance_pct REAL,
    FOREIGN KEY (student_id) REFERENCES Students(student_id),
    FOREIGN KEY (course_id) REFERENCES Courses(course_id)
);

CREATE TABLE Exam_Scores (
    score_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    course_id TEXT,
    marks_obtained REAL,
    grade_point INTEGER,
    FOREIGN KEY (student_id) REFERENCES Students(student_id),
    FOREIGN KEY (course_id) REFERENCES Courses(course_id)
);

CREATE TABLE Placement_Records (
    placement_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    career_domain TEXT,
    package_lpa REAL,
    FOREIGN KEY (student_id) REFERENCES Students(student_id)
);

CREATE VIEW StudentGPATrend AS
SELECT 
    e.student_id,
    c.semester,
    ROUND(SUM(e.grade_point * c.credits) * 1.0 / SUM(c.credits), 2) AS sgpa,
    SUM(CASE WHEN e.grade_point = 0 THEN 1 ELSE 0 END) AS backlogs
FROM Exam_Scores e
JOIN Courses c ON e.course_id = c.course_id
GROUP BY e.student_id, c.semester;
""")

courses = [
    ("CS101", "Mathematics for Data Science", 1, 4, 0),
    ("CS102", "Programming in Python", 1, 4, 0),
    ("CS201", "RDBMS & SQL", 2, 4, 0),
    ("CS202", "Probability & Statistics", 2, 4, 0),
    ("EL301", "Data Mining Techniques", 3, 3, 1),
    ("EL302", "Web & Cloud Engineering", 3, 3, 1),
    ("EL401", "AI & Reasoning", 4, 3, 1),
    ("EL402", "Full Stack Development", 4, 3, 1)
]
cursor.executemany("INSERT INTO Courses VALUES (?, ?, ?, ?, ?)", courses)

departments = ["CSE", "AIDS", "IT"]
random.seed(42)

for sid in range(1001, 1301):
    dept = random.choice(departments)
    cursor.execute("INSERT INTO Students VALUES (?, ?, ?, ?)", (sid, f"Student_{sid}", dept, 2024))
    
    archetype = random.choices(["DS", "SDE", "RISK"], weights=[0.4, 0.4, 0.2])[0]
    
    for cid, _, sem, _, is_elec in courses:
        if is_elec:
            if archetype == "DS" and cid in ["EL302", "EL402"]: continue
            if archetype == "SDE" and cid in ["EL301", "EL401"]: continue
            if archetype == "RISK" and cid in ["EL302", "EL402"]: continue
            
        if archetype == "RISK":
            att = round(random.uniform(45, 72), 1)
            base_marks = (att * 0.55) + random.uniform(-5, 15)
        else:
            att = round(random.uniform(75, 98), 1)
            base_marks = (att * 0.70) + random.uniform(5, 25)
            
        marks = round(min(100, max(15, base_marks)), 1)
        gp = 0 if marks < 40 else min(10, int(marks // 10) + 1)
        
        cursor.execute("INSERT INTO Attendance (student_id, course_id, attendance_pct) VALUES (?, ?, ?)", (sid, cid, att))
        cursor.execute("INSERT INTO Exam_Scores (student_id, course_id, marks_obtained, grade_point) VALUES (?, ?, ?, ?)", (sid, cid, marks, gp))

    if archetype == "DS":
        cursor.execute("INSERT INTO Placement_Records (student_id, career_domain, package_lpa) VALUES (?, ?, ?)", (sid, "Data Science", round(random.uniform(7.5, 16.0), 2)))
    elif archetype == "SDE":
        cursor.execute("INSERT INTO Placement_Records (student_id, career_domain, package_lpa) VALUES (?, ?, ?)", (sid, "Software Dev", round(random.uniform(6.0, 14.0), 2)))

conn.commit()
conn.close()
print("Database updated with realistic backlog distribution!")
