# Probability & Statistics Using R — Connected to SQLite Database
# Run in RStudio or terminal via: Rscript stats_analysis.R
# (If packages aren't installed yet, run: install.packages(c("DBI", "RSQLite")))
library(DBI)
library(RSQLite)

con <- dbConnect(RSQLite::SQLite(), "academic_advisor.db")

# 1. Fetch Exam Scores & Attendance across Departments
df <- dbGetQuery(con, "
  SELECT s.department, c.course_name, a.attendance_pct, e.marks_obtained
  FROM Exam_Scores e
  JOIN Students s ON e.student_id = s.student_id
  JOIN Courses c ON e.course_id = c.course_id
  JOIN Attendance a ON e.student_id = a.student_id AND e.course_id = a.course_id
")

# 2. Descriptive Probability & Distribution Summary
cat("\n--- SUMMARY STATISTICS ---\n")
print(summary(df[, c("attendance_pct", "marks_obtained")]))

# 3. One-Way ANOVA: Compare Marks across Departments (CSE, AIDS, IT)
cat("\n--- ONE-WAY ANOVA (MARKS BY DEPARTMENT) ---\n")
anova_model <- aov(marks_obtained ~ department, data = df)
print(summary(anova_model))

# 4. Pearson Correlation Test (Attendance vs. Marks)
cat("\n--- CORRELATION TEST ---\n")
print(cor.test(df$attendance_pct, df$marks_obtained))

dbDisconnect(con)
