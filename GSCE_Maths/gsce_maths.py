#!/usr/bin/env python3
"""
GCSE Maths Practice App for Edexcel (9-1)
Powered by Claude via AWS Bedrock 
"""

import boto3
import sys
import json
import random

# ── Configuration ──────────────────────────────────────────────────────────────
# Change this to your AWS region if different
AWS_REGION = "us-east-1"

# Claude model on Bedrock
# Must use a cross-region inference profile for claude-sonnet-4-6
MODEL_ID = "us.anthropic.claude-sonnet-4-6"

# ── Bedrock client ─────────────────────────────────────────────────────────────
bedrock = boto3.client(
    service_name="bedrock-runtime",
    region_name=AWS_REGION,
)

# ── Topic bank (mapped to grade bands) ────────────────────────────────────────
TOPIC_POOLS = {
    "low": [
        "ordering decimals", "fractions", "percentages of amounts",
        "basic probability", "factors and multiples", "ratios",
        "reading graphs and charts", "perimeter and area of rectangles",
        "simple equations", "rounding numbers",
    ],
    "mid": [
        "nth term of sequences", "expanding brackets", "factorising expressions",
        "simultaneous equations", "speed distance time", "trigonometry (SOH CAH TOA)",
        "Pythagoras theorem", "compound interest", "pie charts and statistics",
        "transformations (rotation, reflection, translation)",
    ],
    "high": [
        "quadratic equations", "surds and standard form", "circle theorems",
        "vectors", "algebraic proof", "inverse and composite functions",
        "histograms and cumulative frequency", "similar shapes (area/volume scale factors)",
        "iteration", "solving inequalities graphically",
    ],
}

MOTIVATIONAL_QUOTES = [
    "\"Success is the sum of small efforts, repeated day in and day out.\" — Robert Collier",
    "\"You don't have to be great to start, but you have to start to be great.\" — Zig Ziglar",
    "\"Believe you can and you're halfway there.\" — Theodore Roosevelt",
    "\"Maths is not about numbers, equations or algorithms — it is about understanding.\" — William Paul Thurston",
    "\"Every expert was once a beginner. Keep going! 💪\"",
    "\"Your only limit is your mind. You've got this! ⭐\"",
    "\"Hard work beats talent when talent doesn't work hard. Keep practising!\"",
]

# ── Helpers ────────────────────────────────────────────────────────────────────

def banner():
    print("\n" + "=" * 60)
    print("  📐  GCSE Maths Practice  |  Edexcel (9-1)  📐")
    print("=" * 60)

def pick_topic(grade: int) -> str:
    if grade <= 3:
        return random.choice(TOPIC_POOLS["low"])
    elif grade <= 6:
        return random.choice(TOPIC_POOLS["mid"])
    else:
        return random.choice(TOPIC_POOLS["high"])

def get_int(prompt: str, lo: int, hi: int) -> int:
    while True:
        raw = input(prompt).strip()
        if raw.lower() in ("q", "quit", "exit"):
            farewell()
            sys.exit(0)
        try:
            val = int(raw)
            if lo <= val <= hi:
                return val
            print(f"  ⚠  Please enter a number between {lo} and {hi}.")
        except ValueError:
            print("  ⚠  Please enter a whole number.")

def farewell():
    print("\n👋  Thanks for practising! Good luck with your GCSEs! 🌟\n")

# ── Bedrock call ───────────────────────────────────────────────────────────────

def call_claude(prompt: str, max_tokens: int = 800) -> str:
    """Send a message to Claude via Bedrock and return the text response."""
    body = json.dumps({
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": max_tokens,
        "messages": [
            {"role": "user", "content": prompt}
        ],
    })
    response = bedrock.invoke_model(
        modelId=MODEL_ID,
        body=body,
        contentType="application/json",
        accept="application/json",
    )
    result = json.loads(response["body"].read())
    return result["content"][0]["text"].strip()

# ── Claude tasks ───────────────────────────────────────────────────────────────

def extract_json(raw: str) -> dict:
    """Robustly extract and parse a JSON object from a Claude response.
    Handles markdown fences, leading/trailing text, and literal newlines
    inside string values (a common cause of JSONDecodeError).
    """
    # Strip markdown code fences
    if "```" in raw:
        parts = raw.split("```")
        for part in parts:
            part = part.strip()
            if part.startswith("json"):
                part = part[4:].strip()
            if part.startswith("{"):
                raw = part
                break

    # Extract the outermost JSON object
    start = raw.find("{")
    end   = raw.rfind("}") + 1
    if start != -1 and end > start:
        raw = raw[start:end]

    # Try parsing as-is first
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass

    # Fix unescaped control characters inside JSON string values
    result  = []
    in_str  = False
    escaped = False
    for ch in raw:
        if escaped:
            result.append(ch)
            escaped = False
        elif ch == "\\":
            result.append(ch)
            escaped = True
        elif ch == '"':
            result.append(ch)
            in_str = not in_str
        elif in_str and ch == "\n":
            result.append("\\n")
        elif in_str and ch == "\r":
            result.append("\\r")
        elif in_str and ch == "\t":
            result.append("\\t")
        else:
            result.append(ch)

    return json.loads("".join(result))


def generate_question(grade: int, topic: str) -> dict:
    prompt = f"""You are an Edexcel GCSE Mathematics examiner (9-1 specification).
Generate ONE exam-style question on the topic: {topic}
This question should be appropriate for a student aiming for grade {grade}.

Respond ONLY with valid JSON (no markdown, no extra text) in exactly this format:
{{
  "question": "Full question text here, including any necessary information",
  "marks": <integer 1-5>,
  "calculator_allowed": <true or false>,
  "worked_solution": "Full worked solution with every step shown clearly",
  "key_concepts": ["concept1", "concept2"]
}}

Rules:
- The question must be realistic Edexcel exam style.
- calculator_allowed must be true for these topics (Paper 2/3): trigonometry, Pythagoras, compound interest,
  speed/distance/time, standard form, surds, histograms, cumulative frequency, similar shapes, iteration,
  circle theorems, vectors, simultaneous equations, pie charts, statistics, transformations, percentages,
  ratios, reading graphs and charts.
- calculator_allowed must be false for these topics (Paper 1 non-calculator): ordering decimals, fractions,
  basic probability, factors and multiples, nth term, expanding brackets, factorising, simple equations,
  rounding, algebraic proof, solving inequalities, sequences.
- If the topic does not clearly fall into non-calculator, set calculator_allowed to true.
- worked_solution must show full method, not just the answer.
- key_concepts are the mathematical skills tested (2-3 items).
"""
    raw = call_claude(prompt, max_tokens=800)
    return extract_json(raw)


def mark_answer(question: str, worked_solution: str, student_answer: str, marks: int) -> dict:
    prompt = f"""You are a fair and encouraging Edexcel GCSE Maths examiner.

QUESTION:
{question}

MARKS AVAILABLE: {marks}

OFFICIAL WORKED SOLUTION:
{worked_solution}

STUDENT'S ANSWER / WORKING:
{student_answer}

Mark the student's response following Edexcel mark-scheme principles:
- Award method marks (M) for correct method even if arithmetic slip.
- Award accuracy marks (A) only if method is correct.
- Give follow-through marks where appropriate.

Respond ONLY with valid JSON (no markdown) in exactly this format:
{{
  "marks_awarded": <integer 0 to {marks}>,
  "grade_for_question": "<one of: Correct, Mostly Correct, Partially Correct, Incorrect>",
  "feedback": "Honest, specific, encouraging feedback (2-4 sentences).",
  "correction": "Show the correct steps if errors were made. If fully correct write: Well done — fully correct!",
  "topic_strength": "<one of: Strong, Developing, Needs Work>"
}}
"""
    raw = call_claude(prompt, max_tokens=600)
    return extract_json(raw)


def generate_analysis(results: list, target_grade: int) -> str:
    summary = json.dumps(results, indent=2)
    prompt = f"""You are a supportive GCSE Maths tutor reviewing a student's practice session.

TARGET GRADE: {target_grade}
SESSION RESULTS:
{summary}

Write a clear, honest, encouraging end-of-session report. Include:
1. Overall performance summary (marks out of total, percentage).
2. Topics where the student performed WELL (be specific).
3. Topics that NEED IMPROVEMENT (be specific and constructive).
4. 2-3 practical revision tips tailored to the weak areas.
5. A short warm motivational closing message.

Keep it friendly — this is a Year 10 student. Use plain text with clear headings (===).
Do NOT use markdown symbols like * or -; use plain dashes or numbers instead.
"""
    return call_claude(prompt, max_tokens=1000)

# ── Main app loop ──────────────────────────────────────────────────────────────

def main():
    banner()
    print("\nWelcome! Type 'q' or 'quit' at any prompt to exit.\n")

    num_questions = get_int("How many questions would you like? (1-20): ", 1, 20)
    target_grade  = get_int("What grade are you aiming for? (1-9): ", 1, 9)

    print(f"\n✅  Starting a {num_questions}-question session targeting grade {target_grade}.\n")
    print("─" * 60)

    results = []
    total_marks_available = 0
    total_marks_awarded   = 0

    for q_num in range(1, num_questions + 1):
        topic = pick_topic(target_grade)

        print(f"\n📝  Question {q_num} of {num_questions}  |  Topic: {topic}")
        print("   Generating question, please wait…")

        try:
            q_data = generate_question(target_grade, topic)
        except Exception as e:
            print(f"   ⚠  Could not generate question: {e}. Skipping.")
            continue

        calc_note = "✅ Calculator ALLOWED" if q_data["calculator_allowed"] else "🚫 NO calculator — mental / written methods only"
        print(f"\n   {calc_note}")
        print(f"   [{q_data['marks']} mark{'s' if q_data['marks'] > 1 else ''}]\n")
        print("=" * 60)
        print(q_data["question"])
        print("=" * 60)

        print("\n✏️   Write your working below.")
        print("     (Press ENTER twice when done, or type 'skip' to skip)")
        print("     (Type 'q' to quit the session)\n")

        lines = []
        empty_count = 0
        quit_early = False

        while True:
            line = input()
            if line.lower() in ("q", "quit", "exit"):
                quit_early = True
                break
            if line.lower() == "skip":
                lines = ["[No answer provided]"]
                break
            if line == "":
                empty_count += 1
                if empty_count >= 2:
                    break
            else:
                empty_count = 0
                lines.append(line)

        if quit_early:
            print("\n⏹  Exiting session early…")
            break

        student_answer = "\n".join(lines) if lines else "[No answer provided]"

        print("\n   Marking your answer…")
        try:
            marking = mark_answer(
                q_data["question"],
                q_data["worked_solution"],
                student_answer,
                q_data["marks"],
            )
        except Exception as e:
            print(f"   ⚠  Could not mark answer: {e}. Skipping.")
            continue

        awarded   = marking["marks_awarded"]
        available = q_data["marks"]
        total_marks_available += available
        total_marks_awarded   += awarded

        grade_label = marking["grade_for_question"]
        grade_emoji = {
            "Correct":           "🌟",
            "Mostly Correct":    "✅",
            "Partially Correct": "🔶",
            "Incorrect":         "❌",
        }.get(grade_label, "📊")

        print(f"\n{grade_emoji}  Result: {grade_label}  |  Marks: {awarded}/{available}")
        print(f"\n💬  Feedback:\n{marking['feedback']}")
        if marking["correction"] != "Well done — fully correct!":
            print(f"\n📖  Correction:\n{marking['correction']}")

        results.append({
            "question_number": q_num,
            "topic":           topic,
            "marks_available": available,
            "marks_awarded":   awarded,
            "grade_label":     grade_label,
            "topic_strength":  marking["topic_strength"],
            "key_concepts":    q_data.get("key_concepts", []),
        })

        print("\n" + "─" * 60)

    # ── End of session ─────────────────────────────────────────────────────────
    if not results:
        farewell()
        return

    print("\n\n" + "=" * 60)
    print("  📊  END OF SESSION ANALYSIS")
    print("=" * 60)
    print(f"\n  Questions attempted : {len(results)}")
    print(f"  Total marks         : {total_marks_awarded} / {total_marks_available}")
    pct = round(total_marks_awarded / total_marks_available * 100) if total_marks_available else 0
    print(f"  Percentage          : {pct}%")
    print("\n  Generating your personalised analysis…\n")

    try:
        analysis = generate_analysis(results, target_grade)
        print(analysis)
    except Exception as e:
        print(f"  ⚠  Could not generate analysis: {e}")
        strong = [r for r in results if r["topic_strength"] == "Strong"]
        needs  = [r for r in results if r["topic_strength"] == "Needs Work"]
        print(f"\n  Strong topics : {', '.join(r['topic'] for r in strong) or 'None yet'}")
        print(f"  Needs work    : {', '.join(r['topic'] for r in needs) or 'None identified'}")

    print("\n" + "─" * 60)
    print(f"\n🌟  {random.choice(MOTIVATIONAL_QUOTES)}\n")
    farewell()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋  Session interrupted. See you next time!\n")
        sys.exit(0)