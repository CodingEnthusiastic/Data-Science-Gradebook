"""
Analysis script: compute topic-level scores, identify data problems,
rank students, section averages. Output used for professor_view.md and reply.
"""
import csv
import math
from datetime import datetime, timezone
from collections import defaultdict

EXPORT_TIME = datetime(2026, 11, 20, 12, 0, 0, tzinfo=timezone.utc)

def parse_dt(s):
    if not s: return None
    s = s.strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt).replace(tzinfo=timezone.utc)
        except ValueError: pass
    return None

def read_csv(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

students    = read_csv("data/students.csv")
enrollments = read_csv("data/enrollments.csv")
assessments = read_csv("data/assessments.csv")
questions   = read_csv("data/questions.csv")
responses   = read_csv("data/responses.csv")
submissions = read_csv("data/assignment_submissions.csv")
regrades    = read_csv("data/regrades.csv")
grades_csv  = read_csv("grades.csv")

student_name = {s["student_id"]: s["name"] for s in students}
student_email = {s["student_id"]: s["email"] for s in students}

active = {}
for e in enrollments:
    if e["status"] == "active" and not e["student_id"].startswith("s9"):
        active[e["student_id"]] = e["section"]

# regrade map
regrade_map = {}
for rg in regrades:
    key = (rg["student_id"], rg["question_id"])
    rg_time = parse_dt(rg["regraded_at"])
    if key not in regrade_map or (rg_time and rg_time > regrade_map[key]["regraded_at"]):
        regrade_map[key] = {"new_score": float(rg["new_score"]), "regraded_at": rg_time}

q_info = {q["question_id"]: q for q in questions}

# ── 1. Topic-level analysis (quiz + midterm) ───────────────────────────────
topic_earned  = defaultdict(float)
topic_possible = defaultdict(float)
topic_question_counts = defaultdict(int)

for r in responses:
    sid = r["student_id"]
    if sid not in active: continue
    qi = q_info.get(r["question_id"])
    if not qi: continue

    # use regraded score if available
    key = (sid, r["question_id"])
    if key in regrade_map:
        score = regrade_map[key]["new_score"]
        graded = True
    else:
        score_str = r["score"].strip() if r["score"] else ""
        graded_at = parse_dt(r["graded_at"]) if r["graded_at"] else None
        if not score_str or graded_at is None:
            continue  # skip ungraded
        score = float(score_str)
        graded = True

    topic = qi["topic"]
    pts = int(qi["points"])
    topic_earned[topic]  += score
    topic_possible[topic] += pts

print("\n=== TOPIC PERFORMANCE ===")
topic_pcts = []
for t in sorted(topic_possible):
    pct = topic_earned[t] / topic_possible[t] * 100 if topic_possible[t] else 0
    topic_pcts.append((t, pct, topic_earned[t], topic_possible[t]))
    print(f"  {t:25s} {pct:5.1f}%  ({topic_earned[t]:.0f}/{topic_possible[t]:.0f})")

# ── 2. Per-student grade and ranking ──────────────────────────────────────
print("\n=== GRADE RANKING ===")
grade_rows = []
for r in grades_csv:
    if r["student_id"] not in active: continue
    g = r["grade"]
    grade_rows.append({
        "student_id": r["student_id"],
        "name":       r["name"],
        "section":    r["section"],
        "grade":      float(g) if g else None,
    })

grade_rows.sort(key=lambda x: (x["grade"] is None, -(x["grade"] or 0)))
for i, r in enumerate(grade_rows, 1):
    g = f"{r['grade']:.2f}%" if r["grade"] is not None else "N/A"
    print(f"  {i:2d}. {r['student_id']}  {r['name']:25s}  {g:8s}  Section {r['section']}")

# ── 3. Section averages ────────────────────────────────────────────────────
print("\n=== SECTION AVERAGES ===")
sec_grades = defaultdict(list)
for r in grade_rows:
    if r["grade"] is not None:
        sec_grades[r["section"]].append(r["grade"])
for sec in sorted(sec_grades):
    grades = sec_grades[sec]
    avg = sum(grades) / len(grades)
    print(f"  Section {sec}: {avg:.2f}% (n={len(grades)})")

# ── 4. Data problems ──────────────────────────────────────────────────────
print("\n=== DATA PROBLEMS ===")

# P1: s1018 midterm - several questions have no response row at all
print("\nP1: s1018 midterm - check response coverage")
s1018_mid = [r for r in responses if r["student_id"]=="s1018" and r["question_id"].startswith("midterm")]
print(f"  Questions found: {[r['question_id'] for r in s1018_mid]}")
all_mid_q = [q["question_id"] for q in questions if q["assessment_id"]=="midterm"]
answered = {r["question_id"] for r in s1018_mid}
missing_q = [q for q in all_mid_q if q not in answered]
print(f"  Missing questions in responses: {missing_q}")

# P2: Duplicate/conflicting responses
print("\nP2: Students with >1 response per question (same sitting or different)")
resp_counts = defaultdict(list)
for r in responses:
    if r["student_id"] in active:
        resp_counts[(r["student_id"], r["question_id"])].append(r)
dups = {k: v for k, v in resp_counts.items() if len(v) > 1}
if dups:
    for k, v in list(dups.items())[:10]:
        print(f"  {k}: {len(v)} responses")
else:
    print("  None found.")

# P3: s1027 and s1028 midterm - null scores
print("\nP3: Null scores in responses")
null_scores = [r for r in responses if r["student_id"] in active and not r["score"].strip() and r["question_id"].startswith("midterm")]
for r in null_scores:
    print(f"  {r['student_id']} {r['question_id']} submitted={r['submitted_at']} score=NULL graded_at={r['graded_at']}")

# P4: s1041 quiz2 submitted after due date (later date than others)
print("\nP4: Anomalous submission dates")
due_dates = {a["assessment_id"]: parse_dt(a["due_at"]) for a in assessments}
for r in responses:
    if r["student_id"] not in active: continue
    sub_at = parse_dt(r["submitted_at"])
    qi = q_info.get(r["question_id"])
    if not qi: continue
    aid = qi["assessment_id"]
    due = due_dates.get(aid)
    if sub_at and due:
        days_late = (sub_at - due).total_seconds() / 86400
        if days_late > 2:
            print(f"  {r['student_id']} {r['question_id']} submitted {days_late:.1f}d late (submitted={r['submitted_at']}, due={due})")

# P5: Test/sandbox accounts in active enrollment
print("\nP5: Test accounts in active enrollment")
for e in enrollments:
    if e["status"] == "active" and e["student_id"].startswith("s9"):
        print(f"  {e['student_id']} is active in course")

# P6: s1013, s1018, s1019, s1024, s1034, s1041 hw3 submitted but not graded
print("\nP6: Submissions with score blank (not graded)")
for s in submissions:
    if s["student_id"] not in active: continue
    if not s["score"].strip():
        print(f"  {s['student_id']} {s['assessment_id']} submitted={s['submitted_at']} score=BLANK")

# P7: s1020 hw1 - missing submission (no hw1 for s1020)
print("\nP7: Missing hw submissions for active students (due before export)")
hw_due = {a["assessment_id"]: parse_dt(a["due_at"]) for a in assessments if a["category"]=="assignment"}
sub_lookup = defaultdict(set)
for s in submissions:
    sub_lookup[s["student_id"]].add(s["assessment_id"])
for sid in sorted(active.keys()):
    for aid, due in sorted(hw_due.items()):
        if due < EXPORT_TIME and aid not in sub_lookup[sid]:
            print(f"  {sid} missing {aid} (due {due})")
