import sqlite3
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from analytics_engine import (
    run_statistical_analysis,
    mine_career_patterns,
    train_risk_model,
    expert_reasoning_advisor,
    DB_PATH
)

st.set_page_config(page_title="Academic Early-Warning & Career Advisor", layout="wide")
st.title("🎓 Academic Early-Warning & Career Path Recommender")
st.caption("Integrated RDBMS (SQLite), Statistical Inference, Apriori Data Mining & AI Expert Reasoning System")

# Load analytical outputs
raw_df, corr, p_corr, f_stat, p_anova, subject_stats = run_statistical_analysis()
career_rules = mine_career_patterns()
student_risk_df, model_acc = train_risk_model()

tab1, tab2, tab3 = st.tabs([
    "📊 Cohort Stats & Bottlenecks",
    "🚨 Student Early-Warning & Expert Advisor",
    "🧭 Career Path & Elective Mining"
])

# --- TAB 1: MATH, STATS & VISUALIZATION ---
with tab1:
    st.subheader("Statistical & Departmental Performance Overview")
    c1, c2, c3 = st.columns(3)
    c1.metric("Attendance–Marks Correlation (r)", f"{corr}", f"p-value: {p_corr}")
    c2.metric("Department ANOVA F-Statistic", f"{f_stat}", f"p-value: {p_anova}")
    c3.metric("AI Risk Model Accuracy", f"{model_acc}%", "Random Forest Classifier")
    col_left, col_right = st.columns(2)
    with col_left:
        fig_scatter = px.scatter(
            raw_df, x="attendance_pct", y="marks_obtained", color="department",
            title="Attendance vs. Exam Marks Across Departments",
            labels={"attendance_pct": "Attendance (%)", "marks_obtained": "Marks Obtained"},
            opacity=0.6
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
    with col_right:
        fig_bar = px.bar(
            subject_stats, x="course_name", y="failure_rate_pct", color="std_dev",
            title="Subject Failure Rate (%) & Score Standard Deviation",
            labels={"course_name": "Course", "failure_rate_pct": "Failure Rate (%)", "std_dev": "Std Dev"}
        )
        st.plotly_chart(fig_bar, use_container_width=True)

# --- TAB 2: AI EARLY-WARNING & EXPERT SYSTEM ---
with tab2:
    st.subheader("Individual Student Risk Assessment & Reasoning Engine")
    col_sel1, col_sel2 = st.columns(2)
    selected_id = col_sel1.selectbox("Select Student ID", student_risk_df["student_id"].tolist())
    target_career = col_sel2.selectbox("Student's Target Career Goal", ["Data Science", "Software Dev"])
    student_info = student_risk_df[student_risk_df["student_id"] == selected_id].iloc[0]
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Department", student_info["department"])
    m2.metric("Avg Attendance", f"{student_info['avg_attendance']:.1f}%")
    m3.metric("Early Sem Avg", f"{student_info['early_avg_marks']:.1f}")
    m4.metric("Backlog Risk Probability", f"{student_info['risk_probability']}%")
    st.markdown("### 🧠 Expert Reasoning System Recommendations")
    for rec in expert_reasoning_advisor(student_info, target_career):
        st.info(rec)
    # Query SQLite View for Semester GPA Trend
    conn = sqlite3.connect(DB_PATH)
    gpa_df = pd.read_sql_query(f"SELECT * FROM StudentGPATrend WHERE student_id = {selected_id}", conn)
    conn.close()
    fig_gpa = px.line(
        gpa_df, x="semester", y="sgpa", markers=True,
        title=f"Semester GPA (SGPA) Trajectory — Student {selected_id}",
        labels={"semester": "Semester", "sgpa": "SGPA (10-Point Scale)"}
    )
    fig_gpa.update_yaxes(range=[0, 10])
    st.plotly_chart(fig_gpa, use_container_width=True)

# --- TAB 3: DATA MINING & SKILL RADAR ---
with tab3:
    st.subheader("Mined Elective-to-Career Association Rules (Apriori)")
    st.dataframe(career_rules.style.format({"support": "{:.2f}", "confidence": "{:.2f}", "lift": "{:.2f}"}), use_container_width=True)
    st.subheader("Student Subject Mastery Radar")
    conn = sqlite3.connect(DB_PATH)
    radar_df = pd.read_sql_query(f"""
        SELECT c.course_name, e.marks_obtained
        FROM Exam_Scores e JOIN Courses c ON e.course_id = c.course_id
        WHERE e.student_id = {selected_id}
    """, conn)
    conn.close()
    fig_radar = go.Figure(data=go.Scatterpolar(
        r=radar_df["marks_obtained"],
        theta=radar_df["course_name"],
        fill="toself",
        name=f"Student {selected_id}"
    ))
    fig_radar.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100])), title=f"Subject Score Profile — Student {selected_id}")
    st.plotly_chart(fig_radar, use_container_width=True)
