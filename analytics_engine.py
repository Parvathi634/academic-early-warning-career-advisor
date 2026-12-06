import sqlite3
import pandas as pd
import numpy as np
from scipy import stats
from mlxtend.frequent_patterns import apriori, association_rules
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

DB_PATH = "academic_advisor.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

# 1. MATH & STATISTICS MODULE (Correlation, ANOVA & Failure Variance)
def run_statistical_analysis():
    conn = get_connection()
    query = """
    SELECT s.student_id, s.department, c.course_name, a.attendance_pct, e.marks_obtained, e.grade_point
    FROM Exam_Scores e
    JOIN Students s ON e.student_id = s.student_id
    JOIN Courses c ON e.course_id = c.course_id
    JOIN Attendance a ON e.student_id = a.student_id AND e.course_id = a.course_id
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    # Pearson Correlation between Attendance and Marks
    corr, p_val_corr = stats.pearsonr(df["attendance_pct"], df["marks_obtained"])
    # One-Way ANOVA across Departments (CSE, AIDS, IT)
    groups = [group["marks_obtained"].values for _, group in df.groupby("department")]
    f_stat, p_val_anova = stats.f_oneway(*groups)
    # Subject-wise Failure Rate & Standard Deviation
    df["failed"] = (df["grade_point"] == 0).astype(int)
    subject_stats = df.groupby("course_name").agg(
        avg_marks=("marks_obtained", "mean"),
        std_dev=("marks_obtained", "std"),
        failure_rate_pct=("failed", lambda x: round(x.mean() * 100, 1))
    ).reset_index()
    return df, round(corr, 3), round(p_val_corr, 5), round(f_stat, 3), round(p_val_anova, 4), subject_stats

# 2. DATA MINING MODULE (Apriori Elective -> Career Association Rules)
def mine_career_patterns():
    conn = get_connection()
    query = """
    SELECT p.student_id, c.course_name, p.career_domain
    FROM Placement_Records p
    JOIN Exam_Scores e ON p.student_id = e.student_id
    JOIN Courses c ON e.course_id = c.course_id
    WHERE c.is_elective = 1
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    items = pd.concat([
        df[["student_id", "course_name"]].rename(columns={"course_name": "item"}),
        df[["student_id", "career_domain"]].drop_duplicates().assign(item=lambda x: "Career: " + x["career_domain"])[["student_id", "item"]]
    ])
    basket = pd.crosstab(items["student_id"], items["item"]).astype(bool)
    frequent_itemsets = apriori(basket, min_support=0.15, use_colnames=True)
    rules = association_rules(frequent_itemsets, metric="confidence", min_threshold=0.6)
    career_rules = rules[rules["consequents"].apply(lambda x: any("Career:" in i for i in x))].copy()
    career_rules["Elective_Path"] = career_rules["antecedents"].apply(lambda x: " + ".join(list(x)))
    career_rules["Predicted_Career"] = career_rules["consequents"].apply(lambda x: ", ".join(list(x)).replace("Career: ", ""))
    
    return career_rules[["Elective_Path", "Predicted_Career", "support", "confidence", "lift"]].sort_values(by="lift", ascending=False)

# 3. AI & REASONING MODULE (Random Forest Classifier + Expert Rule System)
def train_risk_model():
    conn = get_connection()
    query = """
    SELECT 
        s.student_id,
        s.name,
        s.department,
        AVG(a.attendance_pct) AS avg_attendance,
        AVG(CASE WHEN c.semester <= 2 THEN e.marks_obtained END) AS early_avg_marks,
        MAX(CASE WHEN e.grade_point = 0 THEN 1 ELSE 0 END) AS has_backlog
    FROM Students s
    JOIN Attendance a ON s.student_id = a.student_id
    JOIN Exam_Scores e ON s.student_id = e.student_id AND a.course_id = e.course_id
    JOIN Courses c ON e.course_id = c.course_id
    GROUP BY s.student_id
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    X = df[["avg_attendance", "early_avg_marks"]]
    y = df["has_backlog"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)
    accuracy = round(clf.score(X_test, y_test) * 100, 1)
    probs = clf.predict_proba(X)
    risk_col = list(clf.classes_).index(1) if 1 in clf.classes_ else 0
    df["risk_probability"] = np.round(probs[:, risk_col] * 100, 1)
    return df, accuracy

def expert_reasoning_advisor(student_row, target_career):
    risk = student_row["risk_probability"]
    att = student_row["avg_attendance"]
    marks = student_row["early_avg_marks"]
    recommendations = []
    # Early-Warning Reasoning Rules
    if risk >= 70 and att < 75:
        recommendations.append("🚨 CRITICAL INTERVENTION: Attendance is below 75% and backlog probability exceeds 70%. Mandate weekly faculty check-ins and attendance recovery.")
    elif risk >= 45:
        recommendations.append("⚠️ MODERATE RISK: Assign peer-tutoring in core quantitative subjects and monitor mid-semester quiz scores.")
    else:
        recommendations.append("✅ ON TRACK: Strong academic standing. Eligible for honors projects and research assistantships.")
    # Career Path & Elective Reasoning Rules
    if target_career == "Data Science":
        if marks < 65:
            recommendations.append("📘 Foundation First: Strengthen Probability & Statistics before enrolling in Data Mining Techniques (EL301) and AI & Reasoning (EL401).")
        else:
            recommendations.append("🎯 Optimal Elective Track: Enroll in Data Mining Techniques (Sem 3) -> AI & Reasoning (Sem 4) to maximize Data Science placement odds.")
    else:
        recommendations.append("💻 Optimal Elective Track: Enroll in Web & Cloud Engineering (Sem 3) -> Full Stack Development (Sem 4) for Software Dev roles.")
    return recommendations

# Quick self-test when run directly
if __name__ == "__main__":
    _, corr, _, f_stat, _, _ = run_statistical_analysis()
    rules = mine_career_patterns()
    _, acc = train_risk_model()
    print(f"Step 3 Complete! Correlation={corr}, ANOVA F={f_stat}, Mined Rules={len(rules)}, AI Accuracy={acc}%")
