# 🎓 Academic Early-Warning & Career Path Recommender

An integrated RDBMS, statistical inference, machine learning, and association rule mining system built to identify academically at-risk students early and recommend data-driven elective tracks aligned with their career goals.

---

## 📌 Project Overview

Educational institutions often detect student backlogs too late for effective intervention, while students choose electives without clear insight into career alignment. This project bridges both gaps through a unified interactive dashboard combining SQLite data storage, R statistical testing, Python machine learning, and an expert reasoning engine.

---

## 🚀 Core Modules & Highlights

### 1. Cohort Stats & Departmental Bottlenecks
* **Statistical Inference (`stats_analysis.R`):** Evaluates the relationship between student attendance and exam performance using Pearson correlation ($r = 0.716, p < 0.001$) and compares departmental variance via one-way ANOVA ($F = 0.741$).
* **Risk Prediction Model (`analytics_engine.py`):** Trains a **Random Forest Classifier** to predict student academic risk across cohorts.
* **Departmental & Subject Insights:** Visualizes attendance-to-marks distributions across **IT**, **CSE**, and **AIDS** departments alongside subject-level failure rates and score standard deviations.

![Cohort Stats & Bottlenecks](proj1.png)

### 2. Individual Student Early-Warning & Expert Advisor
* **Student Risk Profiling:** Tracks individual attendance averages, early-semester scores, and predicted backlog risk probabilities by Student ID.
* **Expert Reasoning Engine:** Delivers targeted academic interventions (such as peer tutoring in core quantitative subjects for moderate-risk students) and recommends optimal semester-by-semester elective progressions (e.g., *Data Mining Techniques* $\rightarrow$ *AI & Reasoning* for Data Science tracks).
* **SGPA Trajectory:** Visualizes semester-by-semester GPA progression for individual learners.

![Student Early-Warning & Expert Advisor](proj2.png)

### 3. Career Path & Elective Association Mining
* **Apriori Association Rule Mining:** Discovers high-confidence elective-to-career pathways from historical student data (e.g., mapping *Web & Cloud Engineering* and *Full Stack Development* to *Software Dev*, or *AI & Reasoning* to *Data Science*).
* **Interactive Rule Explorer:** Displays mined rules ranked by **Support**, **Confidence**, and **Lift** in a filterable data table.

![Career Path & Elective Mining](proj3.png)

---

## 🗂️ Repository Structure

| File | Description |
| :--- | :--- |
| `setup_sqlite.py` | Initializes and populates the relational SQLite database schema for student records, attendance, grades, and electives. |
| `stats_analysis.R` | Performs hypothesis testing, correlation analysis, and departmental ANOVA statistical inference. |
| `analytics_engine.py` | Runs the Random Forest risk classification model, Apriori association rule mining, and expert recommendation logic. |
| `app.py` | Launches the interactive Streamlit web dashboard. |
