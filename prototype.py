"""Runnable TeacherPal prototype.

Start with:
    python prototype.py

The app uses only Python's standard HTTP server. If Pillow is installed, it
also renders realistic submission preview images; otherwise it falls back to a
simple SVG preview.
"""

from __future__ import annotations

import argparse
import copy
import html
import io
import json
import random
import sys
from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse


APP_TITLE = "TeacherPal Teacher Prototype"


DEFAULT_STATE = {
    "assignment": {
        "textbook": "New Century Mathematics",
        "chapter": "Chapter 5: Fractions and Linear Equations",
        "objective": "Check whether students can explain the reasoning behind fraction operations and one-step equations.",
        "question_type": "Mixed short answer",
        "teacher_prompt": "Create a quick formative assignment that reveals hidden misconceptions, not just final answers.",
        "generated_at": "Demo seed",
        "questions": [
            {
                "id": "q1",
                "text": "Solve x + 3 = 7 and write one sentence explaining the inverse operation.",
                "concept": "Linear equations",
                "evidence": "Looks for inverse operation, not only x = 4.",
            },
            {
                "id": "q2",
                "text": "Calculate 2/3 + 1/4. Show how you made the denominators comparable.",
                "concept": "Fraction addition",
                "evidence": "Looks for common denominator reasoning.",
            },
            {
                "id": "q3",
                "text": "A recipe uses 3 cups of flour for 4 cakes. How much flour is needed for 10 cakes?",
                "concept": "Ratio reasoning",
                "evidence": "Looks for multiplicative scaling.",
            },
            {
                "id": "q4",
                "text": "Explain why 1/2 is larger than 1/3 using a diagram or words.",
                "concept": "Fraction size",
                "evidence": "Looks for unit size understanding.",
            },
        ],
    },
    "students": [
        {
            "id": "s1",
            "name": "Aisha Wong",
            "class_name": "7B",
            "submitted": "09:18",
            "trend": "Third fraction flag in two weeks",
            "answers": [
                "Q1: x = 4 because subtract 3 from both sides.",
                "Q2: 2/3 + 1/4 = 3/7",
                "Q3: 7.5 cups, scaled 3 by 2.5.",
                "Q4: 1/2 is bigger because each half is a bigger piece.",
            ],
            "flags": [
                {
                    "id": "f1",
                    "question_id": "q2",
                    "concept": "Fraction addition",
                    "issue": "Added numerators and denominators directly.",
                    "cluster_key": "fraction_common_denominator",
                    "evidence": "Student wrote 2/3 + 1/4 = 3/7 without making equal-sized parts.",
                    "why": "The answer suggests the student treats the denominator as a count to add, not as the size of each part.",
                    "severity": 3,
                    "confidence": "Strong evidence",
                    "status": "needs_review",
                    "suggested_action": "Use one board example with shaded thirds and fourths, then ask this group to explain why sevenths do not appear.",
                    "teacher_note": "",
                }
            ],
        },
        {
            "id": "s2",
            "name": "Marcus Chan",
            "class_name": "7B",
            "submitted": "09:21",
            "trend": "Equation explanations often missing",
            "answers": [
                "Q1: x = 10. I moved the 3.",
                "Q2: 8/12 + 3/12 = 11/12",
                "Q3: 7.5 cups.",
                "Q4: 1/2 is bigger because 2 is smaller.",
            ],
            "flags": [
                {
                    "id": "f2",
                    "question_id": "q1",
                    "concept": "Linear equations",
                    "issue": "Moved terms without inverse operation.",
                    "cluster_key": "equation_inverse_operation",
                    "evidence": "Student wrote x = 10 and described 'moved the 3' without subtracting from both sides.",
                    "why": "The explanation points to a rule imitation pattern rather than balance reasoning.",
                    "severity": 2,
                    "confidence": "Likely",
                    "status": "needs_review",
                    "suggested_action": "Ask the pair to use a balance sentence: 'what keeps both sides equal?'",
                    "teacher_note": "",
                }
            ],
        },
        {
            "id": "s3",
            "name": "Mei Lin",
            "class_name": "7B",
            "submitted": "09:24",
            "trend": "Quiet high scorer, first reasoning flag",
            "answers": [
                "Q1: x = 4.",
                "Q2: 11/12 after changing to twelfths.",
                "Q3: 3 + 6 = 9 cups.",
                "Q4: 1/2 is bigger because the bottom number is smaller.",
            ],
            "flags": [
                {
                    "id": "f3",
                    "question_id": "q3",
                    "concept": "Ratio reasoning",
                    "issue": "Used additive growth instead of multiplicative scaling.",
                    "cluster_key": "ratio_additive_scaling",
                    "evidence": "Student changed 4 cakes to 10 cakes by adding 6, then added 6 cups to 3 cups.",
                    "why": "The work suggests the student matches the increase instead of preserving the cups-per-cake relationship.",
                    "severity": 3,
                    "confidence": "Strong evidence",
                    "status": "needs_review",
                    "suggested_action": "Give this group a quick ratio table with 4, 8, and 10 cakes before independent work.",
                    "teacher_note": "",
                }
            ],
        },
        {
            "id": "s4",
            "name": "Noah Lee",
            "class_name": "7B",
            "submitted": "09:26",
            "trend": "Improving, one uncertain explanation",
            "answers": [
                "Q1: x = 4 because 7 - 3 = 4.",
                "Q2: 11/12",
                "Q3: 7.5 cups, because 10 is 2.5 times 4.",
                "Q4: 1/2 bigger since pieces are bigger, I think.",
            ],
            "flags": [
                {
                    "id": "f4",
                    "question_id": "q4",
                    "concept": "Fraction size",
                    "issue": "Explanation is correct but uncertain.",
                    "cluster_key": "fraction_size_language",
                    "evidence": "Student used correct reasoning but added 'I think', suggesting low confidence.",
                    "why": "This is not a misconception, but it may be worth a light confidence check.",
                    "severity": 1,
                    "confidence": "Uncertain",
                    "status": "needs_review",
                    "suggested_action": "No pull-out needed. Invite the student to explain one diagram to a partner.",
                    "teacher_note": "",
                }
            ],
        },
        {
            "id": "s5",
            "name": "Priya Shah",
            "class_name": "7B",
            "submitted": "09:31",
            "trend": "Two ratio misses this unit",
            "answers": [
                "Q1: x = 4, subtract 3.",
                "Q2: 11/12",
                "Q3: 9 cups. 4 to 10 means +6, so 3 to 9.",
                "Q4: 1/2 is bigger because half the shape is more than a third.",
            ],
            "flags": [
                {
                    "id": "f5",
                    "question_id": "q3",
                    "concept": "Ratio reasoning",
                    "issue": "Used additive growth instead of multiplicative scaling.",
                    "cluster_key": "ratio_additive_scaling",
                    "evidence": "Student added 6 cups when the number of cakes increased by 6.",
                    "why": "This repeats the same additive strategy seen in the previous homework.",
                    "severity": 3,
                    "confidence": "Strong evidence",
                    "status": "needs_review",
                    "suggested_action": "Pair with Mei Lin for a 2-minute ratio table check before the next task.",
                    "teacher_note": "",
                }
            ],
        },
        {
            "id": "s6",
            "name": "Ethan Ho",
            "class_name": "7B",
            "submitted": "09:33",
            "trend": "Neat work, repeated denominator shortcut",
            "answers": [
                "Q1: x = 4.",
                "Q2: 2/3 + 1/4 = 3/7, same as adding parts.",
                "Q3: 7.5 cups.",
                "Q4: 1/2 > 1/3 because the pieces are larger.",
            ],
            "flags": [
                {
                    "id": "f6",
                    "question_id": "q2",
                    "concept": "Fraction addition",
                    "issue": "Added numerators and denominators directly.",
                    "cluster_key": "fraction_common_denominator",
                    "evidence": "Student explicitly called 3/7 'adding parts', which confirms the shortcut.",
                    "why": "This is a stable misconception, not a careless arithmetic slip.",
                    "severity": 3,
                    "confidence": "Strong evidence",
                    "status": "needs_review",
                    "suggested_action": "Use the same mini-demo as Aisha, then ask for one corrected example.",
                    "teacher_note": "",
                }
            ],
        },
    ],
    "activity": [
        "Prototype loaded with 6 submissions and 6 exception-only review items.",
        "Mobile briefing prepared from current AI flags.",
    ],
}


STATE = copy.deepcopy(DEFAULT_STATE)


def now_label() -> str:
    return datetime.now().strftime("%H:%M:%S")


def active_flags(student: dict, include_accepted: bool = True) -> list[dict]:
    flags = []
    for flag in student["flags"]:
        if flag["status"] == "rejected":
            continue
        if not include_accepted and flag["status"] == "accepted":
            continue
        flags.append(flag)
    return flags


def risk_from_score(score: int) -> str:
    if score >= 5:
        return "High"
    if score >= 3:
        return "Watch"
    return "Low"


def recalculate_state(state: dict) -> dict:
    clusters: dict[str, dict] = {}
    top_students = []
    review_count = 0
    accepted_count = 0

    for student in state["students"]:
        score = 0
        needs_review = 0
        accepted = 0
        for flag in student["flags"]:
            if flag["status"] == "rejected":
                continue
            score += int(flag["severity"])
            if flag["status"] == "needs_review":
                needs_review += 1
                review_count += 1
            if flag["status"] == "accepted":
                accepted += 1
                accepted_count += 1

            cluster = clusters.setdefault(
                flag["cluster_key"],
                {
                    "id": flag["cluster_key"],
                    "title": flag["issue"],
                    "concept": flag["concept"],
                    "students": [],
                    "evidence": [],
                    "severity": 0,
                    "action": flag["suggested_action"],
                },
            )
            cluster["students"].append(student["name"])
            cluster["severity"] += int(flag["severity"])
            if len(cluster["evidence"]) < 2:
                cluster["evidence"].append(flag["evidence"])

        student["active_flag_count"] = len(active_flags(student))
        student["needs_review_count"] = needs_review
        student["accepted_count"] = accepted
        student["risk_score"] = score
        student["risk_label"] = risk_from_score(score)
        student["review_minutes"] = max(1, min(6, score + needs_review))
        if score:
            first_flag = active_flags(student)[0]
            top_students.append(
                {
                    "id": student["id"],
                    "name": student["name"],
                    "risk_label": student["risk_label"],
                    "reason": first_flag["issue"],
                    "concept": first_flag["concept"],
                    "minutes": student["review_minutes"],
                    "score": score,
                }
            )

    cluster_list = sorted(
        clusters.values(),
        key=lambda item: (item["severity"], len(item["students"])),
        reverse=True,
    )
    top_students = sorted(top_students, key=lambda item: item["score"], reverse=True)
    total_flags = sum(len(student["flags"]) for student in state["students"])
    active_count = sum(len(active_flags(student)) for student in state["students"])

    state["briefing"] = {
        "read_time": "Under 1 minute",
        "generated_at": now_label(),
        "clusters": cluster_list[:4],
        "top_students": top_students[:4],
        "suggested_flow": [
            "Start with one whole-class model for the biggest misconception.",
            "Give the flagged group a 3-minute partner explanation task.",
            "Check only the uncertain cases after class, not every paper.",
        ],
        "stats": {
            "submissions": len(state["students"]),
            "total_flags": total_flags,
            "active_flags": active_count,
            "needs_review": review_count,
            "accepted": accepted_count,
        },
    }
    state["last_updated"] = now_label()
    return state


def reset_state() -> dict:
    global STATE
    STATE = copy.deepcopy(DEFAULT_STATE)
    STATE["activity"].insert(0, f"{now_label()} - Demo data reset.")
    return recalculate_state(STATE)


def update_assignment(payload: dict) -> dict:
    assignment = STATE["assignment"]
    assignment["textbook"] = payload.get("textbook") or assignment["textbook"]
    assignment["chapter"] = payload.get("chapter") or assignment["chapter"]
    assignment["objective"] = payload.get("objective") or assignment["objective"]
    assignment["question_type"] = payload.get("question_type") or assignment["question_type"]
    assignment["teacher_prompt"] = payload.get("teacher_prompt") or assignment["teacher_prompt"]
    assignment["generated_at"] = now_label()

    objective = assignment["objective"].rstrip(".")
    chapter = assignment["chapter"]
    assignment["questions"] = [
        {
            "id": "q1",
            "text": f"Warm-up: solve a short problem from {chapter} and explain the step that keeps the reasoning valid.",
            "concept": "Prior knowledge check",
            "evidence": "Reveals whether students can explain the rule they use.",
        },
        {
            "id": "q2",
            "text": f"Core check: answer one problem that directly tests: {objective}.",
            "concept": "Target learning objective",
            "evidence": "Looks for reasoning language, diagram, or method evidence.",
        },
        {
            "id": "q3",
            "text": "Near-miss item: choose between two tempting methods and justify which one is valid.",
            "concept": "Misconception probe",
            "evidence": "Separates lucky correct answers from real understanding.",
        },
        {
            "id": "q4",
            "text": "Exit check: write one sentence explaining what mistake a classmate might make here.",
            "concept": "Metacognitive explanation",
            "evidence": "Shows whether the student can identify the misconception in plain language.",
        },
    ]
    STATE["activity"].insert(
        0,
        f"{now_label()} - Assignment regenerated for {assignment['chapter']}.",
    )
    return recalculate_state(STATE)


def update_review(payload: dict) -> tuple[dict, int]:
    student_id = payload.get("student_id")
    flag_id = payload.get("flag_id")
    decision = payload.get("decision")
    note = (payload.get("note") or "").strip()
    allowed = {"accepted", "rejected", "needs_review"}
    if decision not in allowed:
        return {"error": "Decision must be accepted, rejected, or needs_review."}, HTTPStatus.BAD_REQUEST

    for student in STATE["students"]:
        if student["id"] != student_id:
            continue
        for flag in student["flags"]:
            if flag["id"] != flag_id:
                continue
            flag["status"] = decision
            if note:
                flag["teacher_note"] = note
            STATE["activity"].insert(
                0,
                f"{now_label()} - {student['name']}: {flag['issue']} marked {decision}.",
            )
            return recalculate_state(STATE), HTTPStatus.OK
    return {"error": "Student or flag not found."}, HTTPStatus.NOT_FOUND


def submission_asset(student_id: str) -> tuple[bytes, str]:
    student = next((item for item in STATE["students"] if item["id"] == student_id), None)
    if not student:
        return b"Not found", "text/plain; charset=utf-8"

    try:
        from PIL import Image, ImageDraw, ImageFont
    except Exception:
        lines = [
            f"{student['name']} - Chapter Check",
            *student["answers"],
        ]
        safe_lines = "".join(
            f"<text x='35' y='{50 + index * 34}'>{html.escape(line)}</text>"
            for index, line in enumerate(lines)
        )
        svg = (
            "<svg xmlns='http://www.w3.org/2000/svg' width='760' height='980'>"
            "<rect width='100%' height='100%' fill='#fbfaf4'/>"
            "<line x1='84' y1='0' x2='84' y2='980' stroke='#e78989'/>"
            "<g font-family='monospace' font-size='22' fill='#1f2937'>"
            f"{safe_lines}</g></svg>"
        )
        return svg.encode("utf-8"), "image/svg+xml"

    width, height = 760, 980
    rng = random.Random(student_id)
    image = Image.new("RGB", (width, height), "#fbfaf4")
    draw = ImageDraw.Draw(image)
    for y in range(92, height - 38, 44):
        draw.line((28, y, width - 30, y), fill="#d7e5f0", width=2)
    draw.line((86, 26, 86, height - 34), fill="#e7a2a2", width=3)
    draw.rectangle((22, 20, width - 22, height - 20), outline="#d7d1c5", width=2)

    try:
        title_font = ImageFont.truetype("arial.ttf", 25)
        body_font = ImageFont.truetype("arial.ttf", 22)
        small_font = ImageFont.truetype("arial.ttf", 18)
    except Exception:
        title_font = ImageFont.load_default()
        body_font = ImageFont.load_default()
        small_font = ImageFont.load_default()

    draw.text((112, 45), f"{student['name']}  Class {student['class_name']}", fill="#172033", font=title_font)
    draw.text((112, 76), "Chapter 5 quick check", fill="#556270", font=small_font)

    y = 126
    for answer in student["answers"]:
        x = 112 + rng.randint(-3, 3)
        draw.text((x, y + rng.randint(-2, 2)), answer, fill="#26364f", font=body_font)
        y += 78

    flagged_questions = {flag["question_id"] for flag in student["flags"] if flag["status"] != "rejected"}
    for index, qid in enumerate(["q1", "q2", "q3", "q4"]):
        if qid not in flagged_questions:
            continue
        top = 118 + index * 78
        draw.rounded_rectangle((102, top - 8, width - 60, top + 42), radius=8, outline="#dc6b4f", width=3)
        draw.text((width - 192, top + 46), "AI review", fill="#a9472f", font=small_font)

    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue(), "image/png"


HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>TeacherPal Teacher Prototype</title>
  <style>
    :root {
      --bg: #f6f7f2;
      --surface: #ffffff;
      --ink: #172033;
      --muted: #667085;
      --line: #dfe3dc;
      --teal: #127c78;
      --teal-soft: #dff3ef;
      --blue: #345f95;
      --amber: #b46b18;
      --amber-soft: #fff0d7;
      --rose: #b94b4b;
      --rose-soft: #ffe6e2;
      --green: #2d7a46;
      --shadow: 0 16px 38px rgba(23, 32, 51, 0.10);
    }

    * { box-sizing: border-box; }
    body {
      margin: 0;
      min-height: 100vh;
      color: var(--ink);
      background: var(--bg);
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      letter-spacing: 0;
    }

    button, input, textarea, select { font: inherit; }
    button { cursor: pointer; }

    .app-shell {
      display: grid;
      grid-template-columns: 280px minmax(0, 1fr);
      min-height: 100vh;
    }

    .rail {
      border-right: 1px solid var(--line);
      background: #fdfdf9;
      padding: 24px 18px;
      display: flex;
      flex-direction: column;
      gap: 24px;
      position: sticky;
      top: 0;
      height: 100vh;
    }

    .brand {
      display: flex;
      gap: 12px;
      align-items: center;
    }

    .mark {
      width: 44px;
      height: 44px;
      border-radius: 8px;
      display: grid;
      place-items: center;
      background: #f2c84b;
      border: 2px solid #161616;
      font-weight: 900;
    }

    .brand span {
      display: block;
      color: var(--muted);
      font-size: 13px;
      margin-top: 2px;
    }

    .view-tabs {
      display: grid;
      gap: 8px;
    }

    .tab {
      border: 1px solid transparent;
      background: transparent;
      color: #344054;
      display: grid;
      grid-template-columns: 32px 1fr;
      gap: 10px;
      align-items: center;
      text-align: left;
      padding: 10px;
      border-radius: 8px;
    }

    .tab:hover, .tab.active {
      background: #eef4f3;
      border-color: #cbdedb;
      color: #0d4f4c;
    }

    .nav-icon {
      width: 32px;
      height: 32px;
      display: grid;
      place-items: center;
      border-radius: 8px;
      background: var(--surface);
      border: 1px solid var(--line);
      font-weight: 800;
    }

    .rail-metrics {
      margin-top: auto;
      display: grid;
      gap: 10px;
      color: var(--muted);
      font-size: 13px;
    }

    .metric-row {
      display: flex;
      justify-content: space-between;
      gap: 16px;
      padding: 10px 0;
      border-top: 1px solid var(--line);
    }

    main {
      min-width: 0;
      padding: 26px 32px 44px;
    }

    .topbar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      margin-bottom: 24px;
    }

    h1, h2, h3, p { margin-top: 0; }
    h1 {
      font-size: 30px;
      line-height: 1.15;
      margin-bottom: 0;
    }
    h2 { font-size: 20px; margin-bottom: 14px; }
    h3 { font-size: 16px; margin-bottom: 8px; }

    .eyebrow {
      color: var(--teal);
      text-transform: uppercase;
      font-size: 12px;
      font-weight: 800;
      margin-bottom: 6px;
    }

    .status-pill {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      border: 1px solid var(--line);
      background: var(--surface);
      padding: 8px 10px;
      border-radius: 8px;
      color: var(--muted);
      white-space: nowrap;
      font-size: 13px;
    }

    .dot {
      width: 9px;
      height: 9px;
      border-radius: 50%;
      background: var(--green);
    }

    .view { display: none; }
    .view.active { display: block; }

    .two-col {
      display: grid;
      grid-template-columns: minmax(320px, 0.9fr) minmax(420px, 1.1fr);
      gap: 24px;
      align-items: start;
    }

    .section-band {
      background: rgba(255, 255, 255, 0.78);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 20px;
    }

    .field-grid {
      display: grid;
      gap: 14px;
    }

    label {
      display: grid;
      gap: 6px;
      color: #3d4657;
      font-weight: 700;
      font-size: 13px;
    }

    input, textarea, select {
      width: 100%;
      border: 1px solid #ccd4cf;
      background: #fff;
      color: var(--ink);
      border-radius: 8px;
      min-height: 42px;
      padding: 10px 12px;
      outline: none;
    }

    textarea {
      min-height: 96px;
      resize: vertical;
    }

    input:focus, textarea:focus, select:focus {
      border-color: var(--teal);
      box-shadow: 0 0 0 3px rgba(18, 124, 120, 0.14);
    }

    .button-row {
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      align-items: center;
      margin-top: 16px;
    }

    .btn {
      border: 1px solid var(--line);
      background: var(--surface);
      color: var(--ink);
      min-height: 40px;
      padding: 9px 13px;
      border-radius: 8px;
      font-weight: 800;
      display: inline-flex;
      align-items: center;
      gap: 8px;
    }

    .btn.primary {
      background: var(--teal);
      color: #fff;
      border-color: var(--teal);
    }

    .btn.warn {
      border-color: #ecc885;
      background: var(--amber-soft);
      color: #74410c;
    }

    .btn.ghost {
      background: transparent;
    }

    .btn.small {
      min-height: 34px;
      padding: 7px 10px;
      font-size: 13px;
    }

    .question-list, .activity-list, .flag-list, .student-list {
      display: grid;
      gap: 10px;
    }

    .question-card, .flag-card, .student-card, .cluster-card, .action-card {
      border: 1px solid var(--line);
      background: var(--surface);
      border-radius: 8px;
      padding: 14px;
    }

    .question-card {
      display: grid;
      grid-template-columns: 48px 1fr;
      gap: 12px;
    }

    .qid {
      width: 44px;
      height: 44px;
      display: grid;
      place-items: center;
      border-radius: 8px;
      background: var(--teal-soft);
      color: #0d615d;
      font-weight: 900;
    }

    .muted { color: var(--muted); }
    .small-text { font-size: 13px; line-height: 1.45; }

    .tag-row {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
      margin-top: 10px;
    }

    .tag {
      display: inline-flex;
      align-items: center;
      min-height: 26px;
      padding: 4px 8px;
      border-radius: 8px;
      font-size: 12px;
      font-weight: 800;
      background: #edf1f7;
      color: #344e75;
      border: 1px solid #d7dfeb;
    }

    .tag.high { background: var(--rose-soft); color: #913b33; border-color: #f1c4bd; }
    .tag.watch { background: var(--amber-soft); color: #74410c; border-color: #eed09a; }
    .tag.low { background: var(--teal-soft); color: #0d615d; border-color: #b9dfd9; }
    .tag.accepted { background: #e4f3e8; color: #256a3d; border-color: #bde1c7; }
    .tag.rejected { background: #f1f2f4; color: #667085; border-color: #d7dbe0; }

    .review-toolbar {
      display: flex;
      justify-content: space-between;
      gap: 16px;
      flex-wrap: wrap;
      margin-bottom: 18px;
    }

    .segmented {
      display: inline-flex;
      border: 1px solid var(--line);
      background: #fff;
      border-radius: 8px;
      padding: 3px;
    }

    .segmented button {
      border: 0;
      background: transparent;
      border-radius: 6px;
      padding: 8px 10px;
      font-weight: 800;
      color: var(--muted);
    }

    .segmented button.active {
      background: var(--ink);
      color: #fff;
    }

    .review-grid {
      display: grid;
      grid-template-columns: 300px minmax(380px, 1fr) 360px;
      gap: 18px;
      align-items: start;
    }

    .column-title {
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: 10px;
      margin-bottom: 10px;
    }

    .student-card {
      text-align: left;
      width: 100%;
      display: grid;
      gap: 8px;
    }

    .student-card.active {
      outline: 3px solid rgba(18, 124, 120, 0.18);
      border-color: var(--teal);
    }

    .student-main {
      display: flex;
      justify-content: space-between;
      gap: 10px;
      align-items: center;
    }

    .submission-shell {
      background: #e9ece4;
      border: 1px solid #d0d6ce;
      border-radius: 8px;
      padding: 16px;
      min-height: 610px;
    }

    .submission-img {
      width: 100%;
      display: block;
      border-radius: 6px;
      box-shadow: var(--shadow);
      background: #fff;
      aspect-ratio: 760 / 980;
      object-fit: cover;
    }

    .flag-card {
      display: grid;
      gap: 10px;
    }

    .evidence {
      border-left: 4px solid var(--amber);
      background: #fffaf0;
      padding: 10px 12px;
      border-radius: 6px;
      line-height: 1.45;
    }

    .empty-state {
      border: 1px dashed #bdc5c0;
      border-radius: 8px;
      padding: 22px;
      color: var(--muted);
      background: rgba(255, 255, 255, 0.54);
    }

    .briefing-layout {
      display: grid;
      grid-template-columns: 390px minmax(420px, 1fr);
      gap: 26px;
      align-items: start;
    }

    .phone-frame {
      background: #101418;
      border-radius: 28px;
      padding: 14px;
      box-shadow: var(--shadow);
      max-width: 390px;
    }

    .phone-screen {
      background: #fdfdf9;
      border-radius: 18px;
      min-height: 720px;
      overflow: hidden;
      display: grid;
      grid-template-rows: auto 1fr auto;
    }

    .phone-top {
      padding: 18px 18px 12px;
      border-bottom: 1px solid var(--line);
      background: #fff;
    }

    .phone-content {
      padding: 16px;
      display: grid;
      gap: 12px;
      align-content: start;
    }

    .phone-bottom {
      border-top: 1px solid var(--line);
      padding: 12px 16px 18px;
      background: #fff;
    }

    .cluster-card {
      display: grid;
      gap: 8px;
    }

    .cluster-card.top {
      border-color: #e2b66b;
      background: #fffaf0;
    }

    .briefing-panel {
      display: grid;
      gap: 18px;
    }

    .action-card {
      display: grid;
      gap: 10px;
    }

    .student-rank {
      display: grid;
      gap: 8px;
    }

    .rank-row {
      display: grid;
      grid-template-columns: 34px 1fr auto;
      gap: 10px;
      align-items: center;
      border-bottom: 1px solid var(--line);
      padding: 10px 0;
    }

    .rank-num {
      width: 30px;
      height: 30px;
      border-radius: 8px;
      display: grid;
      place-items: center;
      background: var(--ink);
      color: #fff;
      font-weight: 900;
    }

    .toast {
      position: fixed;
      right: 22px;
      bottom: 22px;
      background: var(--ink);
      color: #fff;
      border-radius: 8px;
      padding: 12px 14px;
      box-shadow: var(--shadow);
      transform: translateY(120px);
      transition: transform 0.18s ease;
      z-index: 10;
    }

    .toast.show { transform: translateY(0); }

    @media (max-width: 1180px) {
      .review-grid, .briefing-layout, .two-col {
        grid-template-columns: 1fr;
      }
      .phone-frame { margin: 0 auto; }
    }

    @media (max-width: 820px) {
      .app-shell { grid-template-columns: 1fr; }
      .rail {
        position: static;
        height: auto;
        border-right: 0;
        border-bottom: 1px solid var(--line);
      }
      .view-tabs { grid-template-columns: 1fr; }
      main { padding: 20px 16px 36px; }
      .topbar { align-items: flex-start; flex-direction: column; }
      .review-grid { gap: 24px; }
      .phone-frame { max-width: 100%; }
    }
  </style>
</head>
<body>
  <div class="app-shell">
    <aside class="rail">
      <div class="brand">
        <div class="mark">YB</div>
        <div>
          <strong>TeacherPal</strong>
          <span>Teacher workflow prototype</span>
        </div>
      </div>

      <nav class="view-tabs" aria-label="Prototype screens">
        <button class="tab active" data-view="assignment">
          <span class="nav-icon">1</span>
          <span>Assignment Studio</span>
        </button>
        <button class="tab" data-view="review">
          <span class="nav-icon">2</span>
          <span>Marking Review</span>
        </button>
        <button class="tab" data-view="briefing">
          <span class="nav-icon">3</span>
          <span>Pre-class Briefing</span>
        </button>
      </nav>

      <div class="rail-metrics" id="railMetrics"></div>
    </aside>

    <main>
      <header class="topbar">
        <div>
          <p class="eyebrow">AI-assisted misconception detection</p>
          <h1 id="pageTitle">Assignment Studio</h1>
        </div>
        <div class="status-pill"><span class="dot"></span><span id="lastUpdated">Loading...</span></div>
      </header>

      <section class="view active" id="assignmentView">
        <div class="two-col">
          <form class="section-band" id="assignmentForm">
            <h2>Create a targeted assignment</h2>
            <div class="field-grid">
              <label>Textbook
                <input name="textbook" id="textbookInput" autocomplete="off">
              </label>
              <label>Chapter
                <input name="chapter" id="chapterInput" autocomplete="off">
              </label>
              <label>Learning objective
                <textarea name="objective" id="objectiveInput"></textarea>
              </label>
              <label>Question type
                <select name="question_type" id="questionTypeInput">
                  <option>Mixed short answer</option>
                  <option>Exit ticket</option>
                  <option>Worked example correction</option>
                  <option>Pre-lesson diagnostic</option>
                </select>
              </label>
              <label>Teacher instruction
                <textarea name="teacher_prompt" id="promptInput"></textarea>
              </label>
            </div>
            <div class="button-row">
              <button class="btn primary" type="submit">Generate</button>
              <button class="btn ghost" type="button" id="resetDemo">Reset Demo</button>
            </div>
          </form>

          <div>
            <div class="column-title">
              <div>
                <h2>Generated assignment</h2>
                <p class="muted small-text" id="assignmentMeta"></p>
              </div>
              <span class="tag" id="questionCount">4 items</span>
            </div>
            <div class="question-list" id="questionList"></div>
            <div class="section-band" style="margin-top: 18px;">
              <h3>Recent workflow events</h3>
              <div class="activity-list small-text" id="activityList"></div>
            </div>
          </div>
        </div>
      </section>

      <section class="view" id="reviewView">
        <div class="review-toolbar">
          <div class="segmented" aria-label="Review filter">
            <button data-filter="needs_review" class="active">Needs review</button>
            <button data-filter="all">All flags</button>
            <button data-filter="accepted">Accepted</button>
          </div>
          <button class="btn warn" id="briefingShortcut" type="button">Open briefing</button>
        </div>

        <div class="review-grid">
          <div>
            <div class="column-title">
              <h2>Students</h2>
              <span class="tag" id="studentCount"></span>
            </div>
            <div class="student-list" id="studentList"></div>
          </div>

          <div>
            <div class="column-title">
              <h2>Submission preview</h2>
              <span class="tag" id="submissionStatus"></span>
            </div>
            <div class="submission-shell">
              <img class="submission-img" id="submissionImage" alt="Student homework submission preview">
            </div>
          </div>

          <div>
            <div class="column-title">
              <h2>Teacher decision</h2>
              <span class="tag" id="flagCount"></span>
            </div>
            <div class="flag-list" id="flagList"></div>
          </div>
        </div>
      </section>

      <section class="view" id="briefingView">
        <div class="briefing-layout">
          <div class="phone-frame">
            <div class="phone-screen">
              <div class="phone-top">
                <p class="eyebrow">Before Class</p>
                <h2 style="margin-bottom: 4px;">7B math briefing</h2>
                <p class="muted small-text" id="briefingTime"></p>
              </div>
              <div class="phone-content" id="phoneBriefing"></div>
              <div class="phone-bottom">
                <button class="btn primary" id="startMinute" type="button" style="width: 100%; justify-content: center;">Start 60 sec read</button>
              </div>
            </div>
          </div>

          <div class="briefing-panel">
            <div class="section-band">
              <div class="column-title">
                <h2>Classroom actions</h2>
                <button class="btn small" id="copyBriefing" type="button">Copy summary</button>
              </div>
              <div class="action-card" id="actionList"></div>
            </div>

            <div class="section-band">
              <h2>At-risk ranking</h2>
              <div class="student-rank" id="studentRank"></div>
            </div>
          </div>
        </div>
      </section>
    </main>
  </div>
  <div class="toast" id="toast">Saved</div>

  <script>
    const app = {
      data: null,
      selectedStudentId: null,
      view: "assignment",
      filter: "needs_review",
      timer: null
    };

    const titles = {
      assignment: "Assignment Studio",
      review: "Exception-only Marking Review",
      briefing: "Mobile Pre-class Briefing"
    };

    function escapeHtml(value) {
      return String(value ?? "")
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
    }

    async function postJson(url, payload) {
      const response = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Request failed");
      return data;
    }

    async function loadState() {
      const response = await fetch("/api/state");
      app.data = await response.json();
      if (!app.selectedStudentId && app.data.students.length) {
        const firstFlagged = app.data.students.find(student => student.needs_review_count > 0) || app.data.students[0];
        app.selectedStudentId = firstFlagged.id;
      }
      renderAll();
    }

    function switchView(view) {
      app.view = view;
      document.querySelectorAll(".view").forEach(node => node.classList.remove("active"));
      document.getElementById(`${view}View`).classList.add("active");
      document.querySelectorAll(".tab").forEach(button => {
        button.classList.toggle("active", button.dataset.view === view);
      });
      document.getElementById("pageTitle").textContent = titles[view];
    }

    function riskClass(label) {
      if (label === "High") return "high";
      if (label === "Watch") return "watch";
      return "low";
    }

    function statusLabel(status) {
      if (status === "needs_review") return "Needs review";
      if (status === "accepted") return "Accepted";
      if (status === "rejected") return "Rejected";
      return status;
    }

    function statusClass(status) {
      if (status === "accepted") return "accepted";
      if (status === "rejected") return "rejected";
      return "watch";
    }

    function visibleFlags(student) {
      const flags = student.flags || [];
      if (app.filter === "all") return flags;
      if (app.filter === "accepted") return flags.filter(flag => flag.status === "accepted");
      return flags.filter(flag => flag.status === "needs_review");
    }

    function renderAll() {
      if (!app.data) return;
      renderShell();
      renderAssignment();
      renderReview();
      renderBriefing();
    }

    function renderShell() {
      const stats = app.data.briefing.stats;
      document.getElementById("lastUpdated").textContent = `Updated ${app.data.last_updated}`;
      document.getElementById("railMetrics").innerHTML = `
        <div class="metric-row"><span>Submissions</span><strong>${stats.submissions}</strong></div>
        <div class="metric-row"><span>Needs review</span><strong>${stats.needs_review}</strong></div>
        <div class="metric-row"><span>Active flags</span><strong>${stats.active_flags}</strong></div>
        <div class="metric-row"><span>Briefing</span><strong>${escapeHtml(app.data.briefing.read_time)}</strong></div>
      `;
    }

    function renderAssignment() {
      const assignment = app.data.assignment;
      document.getElementById("textbookInput").value = assignment.textbook;
      document.getElementById("chapterInput").value = assignment.chapter;
      document.getElementById("objectiveInput").value = assignment.objective;
      document.getElementById("questionTypeInput").value = assignment.question_type;
      document.getElementById("promptInput").value = assignment.teacher_prompt;
      document.getElementById("assignmentMeta").textContent =
        `${assignment.textbook} - ${assignment.chapter} - generated ${assignment.generated_at}`;
      document.getElementById("questionCount").textContent = `${assignment.questions.length} items`;
      document.getElementById("questionList").innerHTML = assignment.questions.map((question, index) => `
        <article class="question-card">
          <div class="qid">Q${index + 1}</div>
          <div>
            <h3>${escapeHtml(question.text)}</h3>
            <p class="muted small-text">${escapeHtml(question.evidence)}</p>
            <div class="tag-row"><span class="tag">${escapeHtml(question.concept)}</span></div>
          </div>
        </article>
      `).join("");
      document.getElementById("activityList").innerHTML = app.data.activity.slice(0, 5).map(item =>
        `<div>${escapeHtml(item)}</div>`
      ).join("");
    }

    function renderReview() {
      const students = app.data.students;
      const filteredStudents = students.filter(student => visibleFlags(student).length > 0 || app.filter === "all");
      if (!filteredStudents.some(student => student.id === app.selectedStudentId) && filteredStudents[0]) {
        app.selectedStudentId = filteredStudents[0].id;
      }
      const selected = students.find(student => student.id === app.selectedStudentId) || students[0];

      document.getElementById("studentCount").textContent = `${filteredStudents.length} shown`;
      document.getElementById("studentList").innerHTML = filteredStudents.map(student => `
        <button class="student-card ${student.id === selected.id ? "active" : ""}" data-student="${student.id}">
          <span class="student-main">
            <strong>${escapeHtml(student.name)}</strong>
            <span class="tag ${riskClass(student.risk_label)}">${escapeHtml(student.risk_label)}</span>
          </span>
          <span class="muted small-text">${escapeHtml(student.trend)}</span>
          <span class="small-text">${student.needs_review_count} review item(s), about ${student.review_minutes} min</span>
        </button>
      `).join("") || `<div class="empty-state">No students match this filter.</div>`;

      if (!selected) return;
      document.getElementById("submissionImage").src = `/assets/submission/${selected.id}.png?u=${encodeURIComponent(app.data.last_updated)}`;
      document.getElementById("submissionStatus").textContent = `${escapeHtml(selected.name)} - ${escapeHtml(selected.submitted)}`;

      const flags = visibleFlags(selected);
      document.getElementById("flagCount").textContent = `${flags.length} item(s)`;
      document.getElementById("flagList").innerHTML = flags.map(flag => `
        <article class="flag-card">
          <div class="student-main">
            <h3>${escapeHtml(flag.issue)}</h3>
            <span class="tag ${statusClass(flag.status)}">${statusLabel(flag.status)}</span>
          </div>
          <div class="tag-row">
            <span class="tag">${escapeHtml(flag.concept)}</span>
            <span class="tag ${flag.severity >= 3 ? "high" : flag.severity === 2 ? "watch" : "low"}">Severity ${flag.severity}</span>
            <span class="tag">${escapeHtml(flag.confidence)}</span>
          </div>
          <div class="evidence small-text"><strong>Evidence:</strong> ${escapeHtml(flag.evidence)}</div>
          <p class="small-text muted">${escapeHtml(flag.why)}</p>
          <p class="small-text"><strong>Suggested action:</strong> ${escapeHtml(flag.suggested_action)}</p>
          ${flag.teacher_note ? `<p class="small-text"><strong>Teacher note:</strong> ${escapeHtml(flag.teacher_note)}</p>` : ""}
          <div class="button-row">
            <button class="btn small primary" data-review="${selected.id}:${flag.id}:accepted">Accept</button>
            <button class="btn small" data-review="${selected.id}:${flag.id}:needs_review">Keep open</button>
            <button class="btn small" data-edit="${selected.id}:${flag.id}">Edit note</button>
            <button class="btn small ghost" data-review="${selected.id}:${flag.id}:rejected">Reject</button>
          </div>
        </article>
      `).join("") || `<div class="empty-state">No flags for this student in the current filter.</div>`;
    }

    function renderBriefing() {
      const briefing = app.data.briefing;
      document.getElementById("briefingTime").textContent =
        `${briefing.read_time} - generated ${briefing.generated_at}`;
      document.getElementById("phoneBriefing").innerHTML = briefing.clusters.map((cluster, index) => `
        <article class="cluster-card ${index === 0 ? "top" : ""}">
          <div class="student-main">
            <strong>${escapeHtml(cluster.concept)}</strong>
            <span class="tag ${index === 0 ? "watch" : "low"}">${cluster.students.length} student(s)</span>
          </div>
          <p class="small-text">${escapeHtml(cluster.title)}</p>
          <p class="muted small-text">${cluster.students.map(escapeHtml).join(", ")}</p>
        </article>
      `).join("") || `<div class="empty-state">No active misconception clusters.</div>`;

      document.getElementById("actionList").innerHTML = briefing.suggested_flow.map((action, index) => `
        <div class="rank-row">
          <span class="rank-num">${index + 1}</span>
          <span>${escapeHtml(action)}</span>
          <span class="tag">${index + 1 <= 2 ? "Now" : "Later"}</span>
        </div>
      `).join("");

      document.getElementById("studentRank").innerHTML = briefing.top_students.map((student, index) => `
        <div class="rank-row">
          <span class="rank-num">${index + 1}</span>
          <span>
            <strong>${escapeHtml(student.name)}</strong><br>
            <span class="muted small-text">${escapeHtml(student.reason)} - ${escapeHtml(student.concept)}</span>
          </span>
          <span class="tag ${riskClass(student.risk_label)}">${escapeHtml(student.risk_label)}</span>
        </div>
      `).join("") || `<div class="empty-state">No active at-risk students.</div>`;
    }

    function briefingText() {
      const briefing = app.data.briefing;
      const clusters = briefing.clusters.map(cluster =>
        `- ${cluster.concept}: ${cluster.title} (${cluster.students.join(", ")})`
      ).join("\n");
      const actions = briefing.suggested_flow.map((action, index) => `${index + 1}. ${action}`).join("\n");
      return `TeacherPal briefing\nGenerated: ${briefing.generated_at}\n\nTop clusters:\n${clusters}\n\nActions:\n${actions}`;
    }

    function toast(message) {
      const node = document.getElementById("toast");
      node.textContent = message;
      node.classList.add("show");
      window.setTimeout(() => node.classList.remove("show"), 1800);
    }

    document.addEventListener("click", async event => {
      const tab = event.target.closest("[data-view]");
      if (tab) switchView(tab.dataset.view);

      const filter = event.target.closest("[data-filter]");
      if (filter) {
        app.filter = filter.dataset.filter;
        document.querySelectorAll("[data-filter]").forEach(button => {
          button.classList.toggle("active", button.dataset.filter === app.filter);
        });
        renderReview();
      }

      const studentButton = event.target.closest("[data-student]");
      if (studentButton) {
        app.selectedStudentId = studentButton.dataset.student;
        renderReview();
      }

      const reviewButton = event.target.closest("[data-review]");
      if (reviewButton) {
        const [studentId, flagId, decision] = reviewButton.dataset.review.split(":");
        app.data = await postJson("/api/review", { student_id: studentId, flag_id: flagId, decision });
        toast("Decision saved");
        renderAll();
      }

      const editButton = event.target.closest("[data-edit]");
      if (editButton) {
        const [studentId, flagId] = editButton.dataset.edit.split(":");
        const note = window.prompt("Add a teacher note for this AI flag:");
        if (note !== null) {
          app.data = await postJson("/api/review", { student_id: studentId, flag_id: flagId, decision: "accepted", note });
          toast("Note saved");
          renderAll();
        }
      }
    });

    document.getElementById("assignmentForm").addEventListener("submit", async event => {
      event.preventDefault();
      const payload = Object.fromEntries(new FormData(event.currentTarget).entries());
      app.data = await postJson("/api/generate_assignment", payload);
      toast("Assignment generated");
      renderAll();
    });

    document.getElementById("resetDemo").addEventListener("click", async () => {
      app.data = await postJson("/api/reset", {});
      app.selectedStudentId = null;
      toast("Demo reset");
      renderAll();
    });

    document.getElementById("briefingShortcut").addEventListener("click", () => switchView("briefing"));

    document.getElementById("copyBriefing").addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(briefingText());
        toast("Briefing copied");
      } catch (error) {
        window.prompt("Copy briefing summary:", briefingText());
      }
    });

    document.getElementById("startMinute").addEventListener("click", event => {
      if (app.timer) window.clearInterval(app.timer);
      let remaining = 60;
      event.currentTarget.textContent = `Reading: ${remaining}s`;
      app.timer = window.setInterval(() => {
        remaining -= 1;
        event.currentTarget.textContent = remaining > 0 ? `Reading: ${remaining}s` : "Done";
        if (remaining <= 0) window.clearInterval(app.timer);
      }, 1000);
    });

    loadState().catch(error => {
      console.error(error);
      document.body.innerHTML = `<pre style="padding:24px">${escapeHtml(error.message)}</pre>`;
    });
  </script>
</body>
</html>
"""


class PrototypeHandler(BaseHTTPRequestHandler):
    server_version = "YellowBoxPrototype/1.0"

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path in {"/", "/index.html"}:
            self.send_bytes(HTML.encode("utf-8"), "text/html; charset=utf-8")
            return
        if parsed.path == "/api/state":
            self.send_json(recalculate_state(STATE))
            return
        if parsed.path.startswith("/assets/submission/"):
            student_id = parsed.path.rsplit("/", 1)[-1].split(".", 1)[0]
            data, content_type = submission_asset(student_id)
            status = HTTPStatus.OK if content_type != "text/plain; charset=utf-8" else HTTPStatus.NOT_FOUND
            self.send_bytes(data, content_type, status=status)
            return
        self.send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        payload = self.read_json_body()
        if parsed.path == "/api/generate_assignment":
            self.send_json(update_assignment(payload))
            return
        if parsed.path == "/api/review":
            body, status = update_review(payload)
            self.send_json(body, status=status)
            return
        if parsed.path == "/api/reset":
            self.send_json(reset_state())
            return
        self.send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)

    def read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", 0))
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        content_type = self.headers.get("Content-Type", "")
        try:
            if "application/json" in content_type:
                return json.loads(raw.decode("utf-8"))
            return {key: values[-1] for key, values in parse_qs(raw.decode("utf-8")).items()}
        except json.JSONDecodeError:
            return {}

    def send_json(self, payload: dict, status: int = HTTPStatus.OK) -> None:
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_bytes(body, "application/json; charset=utf-8", status=status)

    def send_bytes(self, body: bytes, content_type: str, status: int = HTTPStatus.OK) -> None:
        self.send_response(int(status))
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        sys.stderr.write("[%s] %s\n" % (now_label(), format % args))


def build_server(host: str, preferred_port: int) -> tuple[ThreadingHTTPServer, int]:
    for port in range(preferred_port, preferred_port + 20):
        try:
            server = ThreadingHTTPServer((host, port), PrototypeHandler)
            server.daemon_threads = True
            return server, port
        except OSError:
            continue
    raise OSError(f"No free port found from {preferred_port} to {preferred_port + 19}.")


def main() -> None:
    parser = argparse.ArgumentParser(description=APP_TITLE)
    parser.add_argument("--host", default="127.0.0.1", help="Host to bind. Default: 127.0.0.1")
    parser.add_argument("--port", type=int, default=8000, help="Preferred port. Default: 8000")
    args = parser.parse_args()

    recalculate_state(STATE)
    server, port = build_server(args.host, args.port)
    print(f"{APP_TITLE} running at http://{args.host}:{port}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
