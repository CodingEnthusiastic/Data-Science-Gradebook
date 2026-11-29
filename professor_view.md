# Professor Dashboard — CS 115: Intro to Data Structures
### Snapshot: 2026-11-20 12:00 UTC · 47 active students graded

---

## Class Overview

| Metric | Value |
|--------|-------|
| Active students | 47 |
| Dropped students | 3 (s1100, s1101, s1102) |
| Test accounts in roster | **2** (s9001, s9002 — see Data Problems) |
| Mean grade | **76.2 %** |
| Median grade | **76.3 %** |
| Highest grade | 94.83 % — Chloe Novak (s1031) |
| Lowest grade | 52.30 % — Daniel Liu (s1010) |

### Grade distribution

| Range | Count |
|-------|-------|
| 90–100 % | 5 |
| 80–89 % | 15 |
| 70–79 % | 15 |
| 60–69 % | 8 |
| Below 60 % | 4 |

---

## Section Averages

| Section | n | Average |
|---------|---|---------|
| A | 24 | 76.17 % |
| B | 20 | 76.36 % |
| C | 3 | 76.49 % |

> Section averages are nearly identical across A, B, and C. No sign of section-level instruction differences yet, though Section C is very small (3 students) and difficult to interpret.

---

## Topics the Class Is Struggling With

**Definition used:** "struggling" = class-wide accuracy below 75 % on graded quiz and midterm questions in that topic.

| Topic | Class accuracy | Assessment |
|-------|---------------|------------|
| 🔴 **Recursion** | **60.1 %** | Quiz 5 + Midterm Q6, Q9 |
| 🟠 **Trees** | **69.6 %** | Quiz 3 Q4–Q5 + Midterm Q4, Q8 |
| 🟡 Heaps | 78.3 % | Quiz 5 Q5, Quiz 6 Q1, Q5 |
| 🟡 Arrays | 78.3 % | Quiz 1 Q3–Q4, Midterm Q1 |
| 🟢 Stacks & queues | 78.8 % | — |
| 🟢 Linked lists | 79.4 % | — |
| 🟢 Hashing | 81.4 % | — |
| 🟢 Big-O | 83.0 % | — |

### Recursion (60.1 %) — most urgent
Quiz 5 showed widespread wrong answers on Q3 (key: D) and Q5 (key: B). Midterm Q9 (written, 5 pts) also shows low scores. Five students (s1001, s1009, s1012, s1027, s1028) have **NULL scores** on midterm Q9 — that is a data issue (see below), but even excluding those, the topic trend is weak.

### Trees (69.6 %)
Quiz 3 Q4 and Q5 (both on trees) had many misses. Midterm Q4 (MC) and Q8 (written) also show low aggregate scores. Trees appears in multiple assessments with consistent weakness.

---

## Students Who Need Help

**Definition:** "needs help" = current grade below 65 %, meaning they are likely failing or in danger without intervention.

| Student | Grade | Key weak areas |
|---------|-------|---------------|
| s1010 Daniel Liu | 52.30 % | Assignments dragging (HW 1 = 54, HW 2 = 55); missing Quiz 5 |
| s1018 Dev Iyer | 52.90 % | Midterm 30 %; HW 3 not graded yet |
| s1017 Ama Silva | 55.97 % | Midterm 46 %; low quiz average |
| s1028 Aarav Boateng | 59.38 % | Midterm Q9 NULL (not graded); low assignments |

> s1013 Nia Haddad has HW 2 missing (counted as 0) and HW 3 not graded — their grade (76.95 %) may shift significantly once HW 3 and midterm details resolve. Flag for follow-up.

---

## Anything in the Course That Looks Wrong

### 1. Five `NULL` scores on Midterm Q9 (written)

Students s1001, s1009, s1012, s1027, and s1028 all have a response row for `midterm_q9` with `submitted_at` populated but `score` and `graded_at` both blank. This is not a data-entry issue for one student — it's five students in the same question. **Likely cause:** a grading batch job failed or the written answers were never assigned to a grader. These students' midterm scores are currently excluded from their grade (rule 4). Once graded, their grades will change.

**Impact:** s1012's midterm is fully excluded, pulling her grade down from an estimated ~78 % to 72.71 %. s1028's grade is also affected.

### 2. Test/sandbox accounts enrolled as active students

`s9001` (Test Student) and `s9002` (Sandbox TA) are marked `active` in the enrollment table. They have submitted responses and assignments — these are not real grades. **They must be excluded from all analytics and reports.** The grade calculator excludes them, but they appear in the raw data.

### 3. s1041 (Sara Ito) — quiz submissions 2–3 days late, but zero penalty applied by the system

Quiz 1 Q2 and Q4 were submitted on 2026-09-14, two days after the 2026-09-11 due date. Quiz 2 questions were submitted on 2026-09-28, three days after the 2026-09-25 due date. The late penalties are applied correctly by this calculator (the quiz scores shrink), but it appears the LMS may not have flagged them visibly. Sara's grades already include these penalties. Worth verifying Sara got communication about the late penalties.

### 4. s1013 missing HW 2 (counted as 0)

s1013 (Nia Haddad) has no submission row for HW 2 (due 2026-10-16). This counts as 0/100 and significantly hurts her grade. If this was a system failure or accidental non-submission, it should be investigated.

### 5. s1020 missing HW 1 (counted as 0)

s1020 (Ivan Nair) has no HW 1 submission. All other students in the roster submitted HW 1. This is likely a real miss, but worth confirming it isn't a submission system error.

---

## Items Still Pending Grading (as of snapshot)

These will update grades when resolved:

| Item | Students affected |
|------|-----------------|
| HW 3 ungraded | s1013, s1018, s1019, s1024, s1034, s1040, s1041 (7 students) |
| Midterm Q9 — NULL scores | s1001, s1009, s1012, s1027, s1028 (5 students) |
| Quiz 6 | Not due until 2026-11-27 — not in grade yet |
| HW 4 | Not due until 2026-12-04 — not in grade yet |

---

## Ranked Student List (all 47 active)

| Rank | Student | Name | Section | Grade |
|------|---------|------|---------|-------|
| 1 | s1031 | Chloe Novak | B | 94.83 % |
| 2 | s1006 | Grace Mensah | A | 93.40 % |
| 3 | s1047 | Mei Walsh | C | 92.23 % |
| 4 | s1011 | Samuel Farah | A | 90.83 % |
| 5 | s1001 | Leo Rossi | A | 90.38 % |
| 6 | s1037 | Noah Dubois | B | 88.50 % |
| 7 | s1009 | Mateo Kim | A | 88.24 % |
| 8 | s1026 | Ethan Tanaka | B | 88.23 % |
| 9 | s1032 | Sofia Hoffman | B | 88.13 % |
| 10 | s1007 | Lena Costa | A | 87.27 % |
| 11 | s1019 | Tariq Chen | A | 86.80 % |
| 12 | s1035 | Marcus Garcia | B | 86.50 % |
| 13 | s1040 | Omar Okafor | B | 85.60 % |
| 14 | s1003 | Zara Byrne | A | 85.57 % |
| 15 | s1014 | Fatima Eze | A | 83.70 % |
| 16 | s1016 | Elena Larsen | A | 82.60 % |
| 17 | s1030 | Hugo Lopez | B | 81.20 % |
| 18 | s1015 | Lucas Rahman | A | 80.43 % |
| 19 | s1005 | Diego Brooks | A | 80.40 % |
| 20 | s1043 | Amara Petrova | B | 80.23 % |
| 21 | s1033 | Priya Asante | B | 79.23 % |
| 22 | s1036 | Ines Quinn | B | 79.10 % |
| 23 | s1002 | Kwame Menon | A | 77.03 % |
| 24 | s1013 | Nia Haddad | A | 76.95 % |
| 25 | s1004 | Kai Ramirez | A | 76.27 % |
| 26 | s1023 | Hana Moreau | A | 75.93 % |
| 27 | s1027 | Maya Sato | B | 75.00 % |
| 28 | s1029 | Nora Bello | B | 74.97 % |
| 29 | s1020 | Ivan Nair | A | 74.52 % |
| 30 | s1034 | Ana Duarte | B | 73.50 % |
| 31 | s1046 | Ben Shah | C | 73.17 % |
| 32 | s1012 | Aisha Fischer | A | 72.71 % |
| 33 | s1039 | Isabel Popov | B | 70.87 % |
| 34 | s1024 | Rosa Owusu | A | 69.20 % |
| 35 | s1008 | Yuki Khan | A | 68.33 % |
| 36 | s1044 | Owen Aziz | B | 66.13 % |
| 37 | s1025 | Jonah Weiss | B | 65.53 % |
| 38 | s1038 | Kofi Martin | B | 64.90 % |
| 39 | s1045 | Layla Vega | C | 64.07 % |
| 40 | s1022 | Arjun Reid | A | 63.17 % |
| 41 | s1021 | Emma Cohen | A | 63.07 % |
| 42 | s1041 | Sara Ito | B | 62.90 % |
| 43 | s1042 | Ravi Adeyemi | B | 62.50 % |
| 44 | s1028 | Aarav Boateng | B | 59.38 % |
| 45 | s1017 | Ama Silva | A | 55.97 % |
| 46 | s1018 | Dev Iyer | A | 52.90 % |
| 47 | s1010 | Daniel Liu | A | 52.30 % |
