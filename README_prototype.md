# TeacherPal Python Prototype

This is a runnable demo prototype based on `Answer.md`.

For a detailed Chinese usage and implementation manual, see `prototype_manual_zh.md`.

## Run

Use Python 3.10 or newer:

```powershell
python prototype.py
```

In this Codex workspace, Python is available here if it is not on PATH:

```powershell
& "C:\Users\colin\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" prototype.py
```

Then open the printed local URL, usually:

```text
http://127.0.0.1:8000
```

## Demo Flow

1. Assignment Studio: change chapter/objective and generate a targeted assignment.
2. Marking Review: inspect AI-flagged student submissions and accept, reject, or annotate the flags.
3. Pre-class Briefing: review misconception clusters, at-risk students, and low-disruption classroom actions.

The prototype uses in-memory demo data. Restarting or pressing `Reset Demo` restores the original sample submissions.
