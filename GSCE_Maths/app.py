#!/usr/bin/env python3
"""
GCSE Maths Practice App — Flask Web UI
Powered by Claude via AWS Bedrock
"""

from flask import Flask, render_template, request, jsonify, session
import random
from GSCE_Maths.gsce_maths import (
    generate_question,
    mark_answer,
    generate_analysis,
    pick_topic,
    MOTIVATIONAL_QUOTES,
)

app = Flask(__name__)
app.secret_key = "gcse-maths-secret-2026"


# ── Routes ─────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/start", methods=["POST"])
def start_session():
    data = request.json
    num_questions = int(data.get("num_questions", 5))
    target_grade  = int(data.get("target_grade", 5))

    # Build topic list upfront
    topics = [pick_topic(target_grade) for _ in range(num_questions)]

    session["num_questions"]  = num_questions
    session["target_grade"]   = target_grade
    session["topics"]         = topics
    session["current_q"]      = 0
    session["results"]        = []
    session["total_available"] = 0
    session["total_awarded"]   = 0

    return jsonify({"status": "ok", "num_questions": num_questions, "target_grade": target_grade})


@app.route("/api/question", methods=["GET"])
def get_question():
    q_index = session.get("current_q", 0)
    topics  = session.get("topics", [])
    grade   = session.get("target_grade", 5)
    total   = session.get("num_questions", 5)

    if q_index >= total:
        return jsonify({"done": True})

    topic = topics[q_index]

    try:
        q_data = generate_question(grade, topic)
    except Exception as e:
        return jsonify({"error": str(e), "topic": topic}), 500

    # Store current question in session for marking
    session["current_question"] = q_data
    session["current_topic"]    = topic

    return jsonify({
        "done":               False,
        "q_num":              q_index + 1,
        "total":              total,
        "topic":              topic,
        "question":           q_data["question"],
        "marks":              q_data["marks"],
        "calculator_allowed": q_data["calculator_allowed"],
        "key_concepts":       q_data.get("key_concepts", []),
    })


@app.route("/api/submit", methods=["POST"])
def submit_answer():
    data           = request.json
    student_answer = data.get("answer", "[No answer provided]").strip() or "[No answer provided]"

    q_data  = session.get("current_question")
    topic   = session.get("current_topic", "")
    results = session.get("results", [])

    if not q_data:
        return jsonify({"error": "No active question"}), 400

    try:
        marking = mark_answer(
            q_data["question"],
            q_data["worked_solution"],
            student_answer,
            q_data["marks"],
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    awarded   = marking["marks_awarded"]
    available = q_data["marks"]

    session["total_available"] = session.get("total_available", 0) + available
    session["total_awarded"]   = session.get("total_awarded",   0) + awarded
    session["current_q"]       = session.get("current_q", 0) + 1

    results.append({
        "question_number": session["current_q"],
        "topic":           topic,
        "marks_available": available,
        "marks_awarded":   awarded,
        "grade_label":     marking["grade_for_question"],
        "topic_strength":  marking["topic_strength"],
        "key_concepts":    q_data.get("key_concepts", []),
    })
    session["results"] = results

    return jsonify({
        "marks_awarded":      awarded,
        "marks_available":    available,
        "grade_for_question": marking["grade_for_question"],
        "feedback":           marking["feedback"],
        "correction":         marking["correction"],
        "topic_strength":     marking["topic_strength"],
        "worked_solution":    q_data["worked_solution"],
    })


@app.route("/api/analysis", methods=["GET"])
def get_analysis():
    results      = session.get("results", [])
    target_grade = session.get("target_grade", 5)
    total_avail  = session.get("total_available", 0)
    total_award  = session.get("total_awarded",   0)
    pct          = round(total_award / total_avail * 100) if total_avail else 0
    quote        = random.choice(MOTIVATIONAL_QUOTES)

    if not results:
        return jsonify({"error": "No results"}), 400

    try:
        analysis = generate_analysis(results, target_grade)
    except Exception as e:
        analysis = f"Could not generate analysis: {e}"

    return jsonify({
        "analysis":        analysis,
        "total_awarded":   total_award,
        "total_available": total_avail,
        "percentage":      pct,
        "quote":           quote,
        "results":         results,
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
