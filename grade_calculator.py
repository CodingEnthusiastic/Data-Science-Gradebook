"""
CS 115 Grade Calculator
Follows syllabus rules exactly:
  1. Score each item (use most recent regrade score)
  2. Late penalty: 10% of possible per day late, up to 50%
  3. Missing work = 0 if due date passed and nothing submitted
  4. Not graded yet = leave out entirely
  5. Drop lowest quiz (by %) if student has >= 2 counting quizzes
  6. Category score = earned / possible over counting items
  7. Weighted average; skip empty categories and rescale weights

Export time: 2026-11-20 12:00 UTC
"""

import csv
import math
from datetime import datetime, timezone
from collections import defaultdict

EXPORT_TIME = datetime(2026, 11, 20, 12, 0, 0, tzinfo=timezone.utc)

def parse_dt(s):
    if not s:
        return None
    s = s.strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            dt = datetime.strptime(s, fmt)
            return dt.replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    return None

def read_csv(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

# ── load data ──────────────────────────────────────────────────────────────────
students       = read_csv("data/students.csv")
enrollments    = read_csv("data/enrollments.csv")
assessments    = read_csv("data/assessments.csv")
questions      = read_csv("data/questions.csv")
responses      = read_csv("data/responses.csv")
submissions    = read_csv("data/assignment_submissions.csv")
regrades       = read_csv("data/regrades.csv")

# ── active students (not dropped) ─────────────────────────────────────────────
# exclude test/sandbox accounts (s9001, s9002)
active = {}
for e in enrollments:
    if e["status"] == "active" and not e["student_id"].startswith("s9"):
        active[e["student_id"]] = e["section"]

student_name = {s["student_id"]: s["name"] for s in students}

# ── build question lookup ──────────────────────────────────────────────────────
q_info = {}       # question_id → {assessment_id, topic, kind, points, answer_key}
for q in questions:
    q_info[q["question_id"]] = {
        "assessment_id": q["assessment_id"],
        "topic":         q["topic"],
        "kind":          q["kind"],
        "points":        int(q["points"]),
        "answer_key":    q["answer_key"],
    }

# ── build assessment lookup ────────────────────────────────────────────────────
assess_info = {}  # assessment_id → {title, category, due_at, points_possible}
for a in assessments:
    assess_info[a["assessment_id"]] = {
        "title":           a["title"],
        "category":        a["category"],
        "due_at":          parse_dt(a["due_at"]),
        "points_possible": int(a["points_possible"]),
    }

# ── regrade map: (student_id, question_id) → new_score ────────────────────────
# use the most recent regraded_at; if multiple, pick highest regraded_at
regrade_map = {}
for rg in regrades:
    key = (rg["student_id"], rg["question_id"])
    rg_time = parse_dt(rg["regraded_at"])
    if key not in regrade_map or (rg_time and rg_time > regrade_map[key]["regraded_at"]):
        regrade_map[key] = {
            "new_score":   float(rg["new_score"]),
            "regraded_at": rg_time,
        }

# ── step 1: score each quiz/midterm question per student ──────────────────────
# responses: group by (student_id, assessment_id) → list of response dicts
quiz_mid_responses = defaultdict(list)  # (student_id, assessment_id) → [resp]
for r in responses:
    aid = q_info.get(r["question_id"], {}).get("assessment_id")
    if aid:
        quiz_mid_responses[(r["student_id"], aid)].append(r)

def effective_score_for_response(r):
    """Return (score, graded_at) applying regrading if applicable."""
    key = (r["student_id"], r["question_id"])
    if key in regrade_map:
        rg = regrade_map[key]
        return rg["new_score"], rg["regraded_at"]
    score_str = r["score"].strip() if r["score"] else ""
    graded_at = parse_dt(r["graded_at"]) if r["graded_at"] else None
    if score_str == "" or graded_at is None:
        return None, None     # not graded yet
    return float(score_str), graded_at

def quiz_midterm_item_score(student_id, assessment_id):
    """
    Returns dict with:
      - earned: float or None
      - possible: int
      - all_graded: bool
      - submitted: bool
      - submitted_at: datetime or None
    """
    resps = quiz_mid_responses[(student_id, assessment_id)]
    if not resps:
        return {"earned": None, "possible": assess_info[assessment_id]["points_possible"],
                "all_graded": False, "submitted": False, "submitted_at": None}

    # submitted_at is shared across all responses in one sitting
    submitted_at = parse_dt(resps[0]["submitted_at"]) if resps else None

    # collect all questions for this assessment (expected)
    expected_qids = {qid for qid, qi in q_info.items() if qi["assessment_id"] == assessment_id}
    # questions the student answered
    answered_qids = {r["question_id"] for r in resps}

    # all expected questions must be answered and graded
    # (a student might not have answered some questions — treat as not graded)
    all_graded = True
    earned = 0.0
    for r in resps:
        score, _ = effective_score_for_response(r)
        if score is None:
            all_graded = False
        else:
            earned += score

    # if any expected question is missing a response entirely, treat as not graded
    for qid in expected_qids:
        if qid not in answered_qids:
            all_graded = False

    if not all_graded:
        earned = None

    return {
        "earned":       earned,
        "possible":     assess_info[assessment_id]["points_possible"],
        "all_graded":   all_graded,
        "submitted":    True,
        "submitted_at": submitted_at,
    }

# ── compute late penalty ───────────────────────────────────────────────────────
def late_penalty(submitted_at, due_at, points_possible):
    """
    Returns the penalty (points to deduct).
    """
    if submitted_at is None or due_at is None:
        return 0
    if submitted_at <= due_at:
        return 0
    diff_seconds = (submitted_at - due_at).total_seconds()
    days_late = math.ceil(diff_seconds / 86400)
    penalty_rate = min(days_late * 0.10, 0.50)
    return penalty_rate * points_possible

# ── build per-student grade breakdown ─────────────────────────────────────────
WEIGHTS = {"quiz": 0.30, "assignment": 0.40, "midterm": 0.30}

rows = []  # for grades.csv

for student_id, section in sorted(active.items()):
    name = student_name.get(student_id, "")
    
    cat_earned  = defaultdict(float)   # category → total earned
    cat_possible = defaultdict(float)  # category → total possible
    item_details = []                  # for traceability

    for aid, ai in assess_info.items():
        due_at   = ai["due_at"]
        category = ai["category"]
        possible = ai["points_possible"]

        if category in ("quiz", "midterm"):
            item = quiz_midterm_item_score(student_id, aid)

            if not item["submitted"]:
                # missing: 0 if due date passed export time
                if due_at and due_at < EXPORT_TIME:
                    # rule 3: count as 0 (after late penalty = 50% deduction at most,
                    # but no submission → 0 by definition)
                    item_details.append({
                        "assessment_id": aid,
                        "category":      category,
                        "status":        "missing",
                        "earned_raw":    0,
                        "earned_final":  0,
                        "possible":      possible,
                        "counts":        True,
                        "dropped":       False,
                    })
                    # counts as 0/possible
                    cat_earned[category]   += 0
                    cat_possible[category] += possible
                else:
                    # not due yet — skip
                    item_details.append({
                        "assessment_id": aid,
                        "category":      category,
                        "status":        "not_due",
                        "earned_raw":    None,
                        "earned_final":  None,
                        "possible":      possible,
                        "counts":        False,
                        "dropped":       False,
                    })
            elif not item["all_graded"]:
                # rule 4: submitted but not fully graded → leave out
                item_details.append({
                    "assessment_id": aid,
                    "category":      category,
                    "status":        "not_graded",
                    "earned_raw":    None,
                    "earned_final":  None,
                    "possible":      possible,
                    "counts":        False,
                    "dropped":       False,
                })
            else:
                # graded: apply late penalty
                penalty = late_penalty(item["submitted_at"], due_at, possible)
                final   = max(item["earned"] - penalty, 0)
                item_details.append({
                    "assessment_id": aid,
                    "category":      category,
                    "status":        "graded",
                    "earned_raw":    item["earned"],
                    "late_penalty":  penalty,
                    "earned_final":  final,
                    "possible":      possible,
                    "counts":        True,
                    "dropped":       False,
                    "submitted_at":  item["submitted_at"],
                })
                cat_earned[category]   += final
                cat_possible[category] += possible

        elif category == "assignment":
            # find submission
            sub = None
            for s in submissions:
                if s["student_id"] == student_id and s["assessment_id"] == aid:
                    sub = s
                    break

            if sub is None:
                if due_at and due_at < EXPORT_TIME:
                    # missing
                    item_details.append({
                        "assessment_id": aid,
                        "category":      category,
                        "status":        "missing",
                        "earned_raw":    0,
                        "earned_final":  0,
                        "possible":      possible,
                        "counts":        True,
                        "dropped":       False,
                    })
                    cat_earned[category]   += 0
                    cat_possible[category] += possible
                else:
                    item_details.append({
                        "assessment_id": aid,
                        "category":      category,
                        "status":        "not_due",
                        "earned_raw":    None,
                        "earned_final":  None,
                        "possible":      possible,
                        "counts":        False,
                        "dropped":       False,
                    })
            else:
                score_str = sub["score"].strip() if sub["score"] else ""
                graded_at = parse_dt(sub["graded_at"]) if sub["graded_at"] else None
                submitted_at = parse_dt(sub["submitted_at"]) if sub["submitted_at"] else None

                if not score_str or graded_at is None:
                    # rule 4: not graded yet
                    item_details.append({
                        "assessment_id": aid,
                        "category":      category,
                        "status":        "not_graded",
                        "earned_raw":    None,
                        "earned_final":  None,
                        "possible":      possible,
                        "counts":        False,
                        "dropped":       False,
                    })
                else:
                    score = float(score_str)
                    penalty = late_penalty(submitted_at, due_at, possible)
                    final = max(score - penalty, 0)
                    item_details.append({
                        "assessment_id": aid,
                        "category":      category,
                        "status":        "graded",
                        "earned_raw":    score,
                        "late_penalty":  penalty,
                        "earned_final":  final,
                        "possible":      possible,
                        "counts":        True,
                        "dropped":       False,
                        "submitted_at":  submitted_at,
                    })
                    cat_earned[category]   += final
                    cat_possible[category] += possible

    # ── step 5: drop lowest quiz ───────────────────────────────────────────────
    quiz_items = [d for d in item_details if d["category"] == "quiz" and d["counts"]]
    if len(quiz_items) >= 2:
        # find lowest by percentage
        for d in quiz_items:
            d["_pct"] = d["earned_final"] / d["possible"] if d["possible"] > 0 else 0

        lowest_pct = min(d["_pct"] for d in quiz_items)
        # pick first occurrence of lowest
        dropped = False
        for d in quiz_items:
            if not dropped and d["_pct"] == lowest_pct:
                # remove its contribution
                cat_earned["quiz"]   -= d["earned_final"]
                cat_possible["quiz"] -= d["possible"]
                d["dropped"] = True
                dropped = True

    # ── step 6 & 7: weighted category scores → current grade ──────────────────
    cat_scores = {}
    for cat, weight in WEIGHTS.items():
        if cat_possible[cat] > 0:
            cat_scores[cat] = cat_earned[cat] / cat_possible[cat]

    if not cat_scores:
        grade_pct = None
    else:
        total_weight = sum(WEIGHTS[c] for c in cat_scores)
        grade_pct = sum(cat_scores[c] * WEIGHTS[c] for c in cat_scores) / total_weight

    def fmt_pct(v):
        return f"{v*100:.2f}%" if v is not None else "N/A"

    rows.append({
        "student_id":        student_id,
        "name":              name,
        "section":           section,
        "grade":             round(grade_pct * 100, 4) if grade_pct is not None else None,
        "quiz_score":        round(cat_scores.get("quiz", 0) * 100, 2) if "quiz" in cat_scores else None,
        "assignment_score":  round(cat_scores.get("assignment", 0) * 100, 2) if "assignment" in cat_scores else None,
        "midterm_score":     round(cat_scores.get("midterm", 0) * 100, 2) if "midterm" in cat_scores else None,
        "quiz_earned":       round(cat_earned["quiz"], 2),
        "quiz_possible":     cat_possible["quiz"],
        "assignment_earned": round(cat_earned["assignment"], 2),
        "assignment_possible": cat_possible["assignment"],
        "midterm_earned":    round(cat_earned["midterm"], 2),
        "midterm_possible":  cat_possible["midterm"],
        # store item_details for traceability
        "_item_details":     item_details,
    })

# ── write grades.csv ───────────────────────────────────────────────────────────
fieldnames = [
    "student_id", "name", "section", "grade",
    "quiz_score", "assignment_score", "midterm_score",
    "quiz_earned", "quiz_possible",
    "assignment_earned", "assignment_possible",
    "midterm_earned", "midterm_possible",
]
with open("grades.csv", "w", newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=fieldnames)
    w.writeheader()
    for r in rows:
        w.writerow({k: r[k] for k in fieldnames})

print("grades.csv written.")

# ── helper: get item details for a student ────────────────────────────────────
def get_student_row(sid):
    for r in rows:
        if r["student_id"] == sid:
            return r
    return None

def get_item_detail(sid, aid):
    row = get_student_row(sid)
    if row:
        for d in row["_item_details"]:
            if d["assessment_id"] == aid:
                return d
    return None

# ── print spot-checks ──────────────────────────────────────────────────────────
for sid in ["s1004", "s1012", "s1007", "s1018"]:
    r = get_student_row(sid)
    if r:
        print(f"\n{sid} ({r['name']}): grade={r['grade']}%")
        print(f"  quiz={r['quiz_score']}%  hw={r['assignment_score']}%  midterm={r['midterm_score']}%")
        for d in r["_item_details"]:
            if d["counts"] or d["status"] in ("not_graded", "missing"):
                dropped_flag = " [DROPPED]" if d.get("dropped") else ""
                penalty_info = f" (penalty={d.get('late_penalty', 0):.1f})" if d.get("late_penalty", 0) > 0 else ""
                ef = d.get('earned_final')
                ef_str = f"{ef:>7.2f}" if ef is not None else "    N/A"
                print(f"  {d['assessment_id']:12s} {d['status']:12s} {ef_str} / {d['possible']}{penalty_info}{dropped_flag}")
