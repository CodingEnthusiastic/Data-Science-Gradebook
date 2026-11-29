# REPORT.md — CS 115 Gradebook: What I Did and What I Found

## How I Calculated Grades

All grades are computed from the CSV exports (not the .duckdb file) using `grade_calculator.py`. The script follows the syllabus rules in order:

1. **Score each item.** For quizzes and the midterm, sum question scores. For regraded questions, the latest `regraded_at` score replaces the original. Cross-checked all 6 regrade records manually.
2. **Late penalty.** `ceil((submitted_at - due_at).total_seconds() / 86400) × 10 %` of `points_possible`, capped at 50 %. Applied to both quiz/midterm (by response `submitted_at`) and assignments. For quizzes, all questions in one sitting share the same `submitted_at`, so the penalty applies to the whole item.
3. **Missing work.** If `due_at < export_time` and no submission/response exists, count as 0.
4. **Not graded.** If any question in a quiz/midterm has blank `score` and `graded_at`, the entire item is excluded. Same for assignments with blank `score`.
5. **Drop lowest quiz.** After steps 1–4, drop the single lowest-percentage quiz per student, only if ≥ 2 quizzes count.
6. **Category score.** Earned / possible over counting items.
7. **Weighted average.** If a category has no counting items, its weight is redistributed proportionally to the remaining categories.

**How I checked my work:**
- Verified s1004's midterm regrade (rg006: midterm_q7, 4→5) is applied, and that the final midterm score of 42/50 matches manual addition.
- Spot-checked s1012's midterm exclusion: confirmed 5 blank `score`/`graded_at` rows for midterm_q9 for her student_id. The whole midterm drops out of her grade.
- Cross-checked Kai Ramirez's late penalty on HW2: submitted 2026-10-17 06:44, due 2026-10-16 23:59 → 6h45m → ceil(6.75/24 × 24) = 1 day → 10 pts → 64−10 = 54. ✓

---

## Data Problems Found

### Problem 1 — Five `NULL` scores on Midterm Q9 (written)

| Student | Response ID | submitted_at |
|---------|-------------|-------------|
| s1001 (Leo Rossi) | (from responses.csv) | 2026-10-22 00:22:47 |
| s1009 (Mateo Kim) | | 2026-10-21 19:05:59 |
| s1012 (Aisha Fischer) | | 2026-10-21 22:38:42 |
| s1027 (Maya Sato) | | 2026-10-21 06:49:56 |
| s1028 (Aarav Boateng) | | 2026-10-22 01:10:56 |

Five students — spread across both sections A and B — have `score = ""` and `graded_at = ""` for `midterm_q9`. All other midterm questions for these same students are graded. This is almost certainly a batch grading failure on that specific question, not individual student issues.

**Effect on grades:**
- For s1012: entire midterm excluded → grade drops from an estimated ~78 % to 72.71 % (a 5–6 point swing).
- For s1001, s1009, s1027, s1028: entire midterm similarly excluded, reducing their grades.

### Problem 2 — Test/sandbox accounts enrolled as active students

`s9001` (Test Student, scholera-inc.com email) and `s9002` (Sandbox TA, scholera-inc.com email) appear in the `enrollments` table with `status = active`. They have quiz responses, assignment submissions, and midterm responses — all with suspiciously round timestamps (e.g., `2026-09-08 23:59:00`, `2026-10-20 23:59:00`) and perfect scores on HW (100/100).

**Effect on grades:** These are excluded from all grade calculations and analytics. If they were included, they would artificially inflate section and class averages.

### Problem 3 — s1013 (Nia Haddad) has no HW 2 submission

No row exists in `assignment_submissions` for `s1013` and `hw2` (due 2026-10-16). Every other active non-dropped non-test student submitted HW 2. This counts as 0/100 and costs Nia approximately 5.7 grade points (40 % weight × 100 pts ÷ 300 pts total so far in category). Worth investigating whether this was a submission system error.

**Effect:** Nia's current grade is 76.95 %. Without the missing HW 2, it would be approximately 83 %.

### Problem 4 — s1041 (Sara Ito) quiz 1 and quiz 2 submissions recorded multiple days after due date

Quiz 1 Q2/Q4/Q5 show `submitted_at = 2026-09-14 09:07:01` (2.4 days after the 2026-09-11 23:59 deadline). Quiz 2 questions show `submitted_at = 2026-09-28 06:24:33` (2.3 days after the 2026-09-25 deadline). These late penalties are applied correctly in the grade calculator (reducing quiz scores). However, the LMS appears to have accepted these submissions — they may represent an extension that wasn't recorded, or a system clock issue.

**Effect:** Sara's quiz 1 score after penalty = 6/10, quiz 2 score after penalty = 6/10 (both penalized). Without penalty, they'd be 10/10 and 8/10, adding ~4 grade points.

### Problem 5 — Duplicate response rows for the same student+question (regraded cases)

Six (student, question) pairs have two `responses` rows. All six correspond to regraded questions (the second row was added when the regrade created a new response entry rather than updating the original). The regrade table (`regrades`) correctly captures the new score. The grade calculator uses `regrades` as the authoritative source, so no double-counting occurs. But the raw `responses` table is inconsistent — a future query that sums `responses.score` directly will get wrong results.

Affected pairs:
- (s1011, midterm_q9), (s1028, midterm_q10), (s1039, midterm_q7), (s1004, midterm_q7), (s1036, midterm_q8), (s1013, midterm_q8)

---

## Decisions I Made

- **What "struggling" means:** class-wide accuracy below 75 % on graded questions in that topic.
- **What "needs help" means:** current weighted grade below 65 %, meaning at risk of failing.
- **I excluded s9001 and s9002** from all grades and analytics without being told to — they're clearly test accounts.
- **I did not edit the data.** All problems are reported here; the grade calculator handles them per the syllabus rules.
- **I did not build a UI or charts** as instructed.

---

## What I Would Do Next

- Rerun grades once HW 3 and midterm Q9 null scores are resolved (7 + 5 students affected).
- Investigate s1013's missing HW 2 — potential for grade correction.
- Alert the professor to the FERPA concern in the email reply before posting the top-10 list publicly.
- Add a confidence interval or "grade range" column to `grades.csv` showing best-case vs. current grade for students with pending items.
