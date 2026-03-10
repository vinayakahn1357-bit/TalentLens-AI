"""
main.py
TalentLens AI™ v2.0 — Flask Application Entry Point
Routes: upload, evaluate, dashboard, export, clear, compare API, insights API
"""

import os
import json
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_file
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

load_dotenv()

from modules.resume_parser import parse_resume, allowed_file
from modules.text_preprocessor import preprocess_resume
from modules.ai_evaluator import evaluate_candidate
from modules.report_generator import (
    build_scorecard, save_to_csv, load_all_candidates,
    get_ranked_candidates, clear_all_candidates, get_csv_path, compute_percentile
)
from modules.dashboard import get_dashboard_analytics

# ─── Flask App Setup ──────────────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "talentlens-secret-2025")

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB max


# ─── Routes ───────────────────────────────────────────────────────────────────

@app.route('/')
def home():
    """Landing / home page."""
    return render_template('home.html')


@app.route('/upload')
def upload():
    """Main upload page."""
    candidates = load_all_candidates()
    ranked = get_ranked_candidates(candidates)
    return render_template('index.html', candidates=ranked)


@app.route('/evaluate', methods=['POST'])
def evaluate():
    """Handle resume + JD upload and run AI evaluation pipeline."""
    # ── Get Job Description ──
    jd_text = request.form.get('job_description', '').strip()
    jd_file = request.files.get('jd_file')

    if jd_file and jd_file.filename and allowed_file(jd_file.filename):
        jd_filename = secure_filename(jd_file.filename)
        jd_path = os.path.join(app.config['UPLOAD_FOLDER'], jd_filename)
        jd_file.save(jd_path)
        try:
            jd_text = parse_resume(jd_path)
        except Exception as e:
            flash(f"Could not read JD file: {e}", "error")
            return redirect(url_for('upload'))
        finally:
            if os.path.exists(jd_path):
                os.remove(jd_path)

    if not jd_text:
        flash("Please provide a Job Description (typed or uploaded).", "error")
        return redirect(url_for('upload'))

    # ── Get Resume Files ──
    resume_files = request.files.getlist('resumes')
    if not resume_files or all(f.filename == '' for f in resume_files):
        flash("Please upload at least one resume.", "error")
        return redirect(url_for('upload'))

    results = []
    errors = []

    for resume_file in resume_files:
        if resume_file.filename == '':
            continue
        if not allowed_file(resume_file.filename):
            errors.append(f"'{resume_file.filename}' is not supported (PDF, DOCX, TXT only).")
            continue

        filename = secure_filename(resume_file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)

        try:
            resume_file.save(filepath)

            # Step 1: Parse
            raw_text = parse_resume(filepath)

            # Step 2: Preprocess (now returns education + experience too)
            preprocessed = preprocess_resume(raw_text)

            # Step 3: AI Evaluate (v2.0 — passes education + experience context)
            evaluation = evaluate_candidate(
                raw_text,
                jd_text,
                preprocessed['name'],
                preprocessed['skills'],
                preprocessed.get('education'),
                preprocessed.get('experience'),
            )

            # Step 4: Build scorecard and save
            scorecard = build_scorecard(preprocessed, evaluation, filename)
            save_to_csv(scorecard)
            results.append(scorecard)

        except Exception as e:
            errors.append(f"Error processing '{filename}': {str(e)}")
        finally:
            if os.path.exists(filepath):
                os.remove(filepath)

    for err in errors:
        flash(err, "warning")

    if results:
        names = ", ".join(r.get('candidate_name', 'Unknown') for r in results)
        flash(f"✅ Successfully evaluated {len(results)} candidate(s): {names}", "success")

    return redirect(url_for('dashboard'))


@app.route('/dashboard')
def dashboard():
    """Dashboard analytics page."""
    analytics = get_dashboard_analytics()

    selected_name = request.args.get('candidate')
    selected = None
    if selected_name:
        all_c = load_all_candidates()
        for c in all_c:
            if c.get('candidate_name') == selected_name:
                selected = c
                # Compute percentile for display
                selected['percentile'] = compute_percentile(c, all_c)
                break

    return render_template('dashboard.html', analytics=analytics, selected=selected)


@app.route('/api/candidate/<name>')
def get_candidate(name):
    """API: get a single candidate's full scorecard as JSON."""
    candidates = load_all_candidates()
    for c in candidates:
        if c.get('candidate_name') == name:
            return jsonify(c)
    return jsonify({"error": "Candidate not found"}), 404


@app.route('/api/compare')
def compare_candidates():
    """API: compare two candidates side-by-side as JSON."""
    name_a = request.args.get('a', '')
    name_b = request.args.get('b', '')
    candidates = load_all_candidates()
    result = {}
    for c in candidates:
        if c.get('candidate_name') == name_a:
            result['candidate_a'] = c
        if c.get('candidate_name') == name_b:
            result['candidate_b'] = c
    if 'candidate_a' not in result or 'candidate_b' not in result:
        return jsonify({"error": "One or both candidates not found"}), 404
    return jsonify(result)


@app.route('/api/insights')
def hiring_insights():
    """API: brief AI-style summary of the talent pool."""
    candidates = load_all_candidates()
    if not candidates:
        return jsonify({"insights": "No candidates evaluated yet."})

    ranked = get_ranked_candidates(candidates)
    top = ranked[0] if ranked else {}
    total = len(candidates)
    avg = round(sum(int(c.get('match_score', 0)) for c in candidates) / total) if total else 0
    strong = sum(1 for c in candidates if c.get('recommendation') in ('Strong Fit', 'Good Fit'))

    insights = (
        f"Out of {total} evaluated candidates, {strong} are recommended for hiring. "
        f"The average match score is {avg}%. "
        f"Top candidate: {top.get('candidate_name', 'N/A')} with {top.get('match_score', 0)}% match — "
        f"{top.get('hiring_decision', '')}."
    )
    return jsonify({"insights": insights, "top_candidate": top.get('candidate_name'), "average_score": avg})


@app.route('/export/csv')
def export_csv():
    """Download the CSV report of all candidates."""
    csv_path = get_csv_path()
    if not os.path.isfile(csv_path):
        flash("No candidates evaluated yet. Upload resumes first.", "error")
        return redirect(url_for('dashboard'))
    return send_file(csv_path, as_attachment=True, download_name="talentlens_candidates.csv")


@app.route('/clear', methods=['POST'])
def clear():
    """Clear all evaluated candidates."""
    clear_all_candidates()
    flash("All candidate records have been cleared.", "info")
    return redirect(url_for('upload'))


if __name__ == '__main__':
    debug_mode = os.getenv("FLASK_DEBUG", "True").lower() == "true"
    app.run(debug=debug_mode, host="0.0.0.0", port=5000)
