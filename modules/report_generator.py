"""
report_generator.py
TalentLens AI™ v2.0 — Scorecard & Reporting Engine
Builds rich scorecards with all new AI fields, JSON sidecar, percentile ranking, and CSV export.
"""

import os
import csv
import json
from datetime import datetime
from typing import Optional

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")
CSV_PATH = os.path.join(OUTPUT_DIR, "candidate_scores.csv")
JSON_PATH = os.path.join(OUTPUT_DIR, "candidate_scores.json")

CSV_HEADERS = [
    "candidate_name", "email", "phone", "linkedin", "github",
    "match_score", "technical_score", "experience_score", "education_score", "cultural_fit_score",
    "recommendation", "risk_assessment", "growth_potential", "education_match",
    "years_experience", "salary_range_estimate",
    "strengths", "missing_skills", "key_highlights", "red_flags",
    "interview_questions", "candidate_summary", "hiring_decision",
    "skills_found", "evaluated_at",
]


def build_scorecard(preprocessed: dict, evaluation: dict, filename: str) -> dict:
    """Build a complete, rich candidate scorecard from v2.0 preprocessing + AI evaluation."""
    return {
        # Identity
        "candidate_name": preprocessed.get("name", "Unknown"),
        "email": preprocessed.get("email", "Not found"),
        "phone": preprocessed.get("phone", "Not found"),
        "linkedin": preprocessed.get("linkedin", "Not found"),
        "github": preprocessed.get("github", "Not found"),
        # Extracted metadata
        "skills_found": preprocessed.get("skills", []),
        "education": preprocessed.get("education", {}),
        "experience": preprocessed.get("experience", {}),
        # AI Scores
        "match_score": evaluation.get("match_score", 0),
        "technical_score": evaluation.get("technical_score", 0),
        "experience_score": evaluation.get("experience_score", 0),
        "education_score": evaluation.get("education_score", 0),
        "cultural_fit_score": evaluation.get("cultural_fit_score", 0),
        # AI Evaluation fields
        "strengths": evaluation.get("strengths", []),
        "missing_skills": evaluation.get("missing_skills", []),
        "key_highlights": evaluation.get("key_highlights", []),
        "red_flags": evaluation.get("red_flags", []),
        "candidate_summary": evaluation.get("candidate_summary", ""),
        "recommendation": evaluation.get("recommendation", "Unknown"),
        "risk_assessment": evaluation.get("risk_assessment", "Unknown"),
        "growth_potential": evaluation.get("growth_potential", "Unknown"),
        "education_match": evaluation.get("education_match", "Unknown"),
        "years_experience": evaluation.get("years_experience", "Unknown"),
        "interview_questions": evaluation.get("interview_questions", []),
        "salary_range_estimate": evaluation.get("salary_range_estimate", "Unknown"),
        "hiring_decision": evaluation.get("hiring_decision", ""),
        # Meta
        "demo_mode": evaluation.get("demo_mode", False),
        "filename": filename,
        "evaluated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


def save_to_csv(scorecard: dict) -> str:
    """Append a scorecard to the CSV file. Creates with headers if missing."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    file_exists = os.path.isfile(CSV_PATH)

    with open(CSV_PATH, 'a', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=CSV_HEADERS)
        if not file_exists:
            writer.writeheader()
        writer.writerow({
            "candidate_name": scorecard.get("candidate_name", ""),
            "email": scorecard.get("email", ""),
            "phone": scorecard.get("phone", ""),
            "linkedin": scorecard.get("linkedin", ""),
            "github": scorecard.get("github", ""),
            "match_score": scorecard.get("match_score", 0),
            "technical_score": scorecard.get("technical_score", 0),
            "experience_score": scorecard.get("experience_score", 0),
            "education_score": scorecard.get("education_score", 0),
            "cultural_fit_score": scorecard.get("cultural_fit_score", 0),
            "recommendation": scorecard.get("recommendation", ""),
            "risk_assessment": scorecard.get("risk_assessment", ""),
            "growth_potential": scorecard.get("growth_potential", ""),
            "education_match": scorecard.get("education_match", ""),
            "years_experience": scorecard.get("years_experience", ""),
            "salary_range_estimate": scorecard.get("salary_range_estimate", ""),
            "strengths": " | ".join(scorecard.get("strengths", [])),
            "missing_skills": " | ".join(scorecard.get("missing_skills", [])),
            "key_highlights": " | ".join(scorecard.get("key_highlights", [])),
            "red_flags": " | ".join(scorecard.get("red_flags", [])),
            "interview_questions": " | ".join(scorecard.get("interview_questions", [])),
            "candidate_summary": scorecard.get("candidate_summary", ""),
            "hiring_decision": scorecard.get("hiring_decision", ""),
            "skills_found": " | ".join(scorecard.get("skills_found", [])),
            "evaluated_at": scorecard.get("evaluated_at", ""),
        })

    # Also update JSON sidecar
    _save_to_json(scorecard)
    return CSV_PATH


def _save_to_json(scorecard: dict):
    """Save/update the JSON sidecar with all candidates in full detail."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    existing = []
    if os.path.isfile(JSON_PATH):
        try:
            with open(JSON_PATH, 'r', encoding='utf-8') as f:
                existing = json.load(f)
        except (json.JSONDecodeError, IOError):
            existing = []

    # Replace if candidate exists (same name), otherwise append
    candidate_name = scorecard.get("candidate_name", "")
    existing = [c for c in existing if c.get("candidate_name") != candidate_name]
    existing.append(scorecard)

    with open(JSON_PATH, 'w', encoding='utf-8') as f:
        json.dump(existing, f, indent=2, ensure_ascii=False)


def load_all_candidates() -> list:
    """Load all candidates — tries JSON first (richer), falls back to CSV."""
    if os.path.isfile(JSON_PATH):
        try:
            with open(JSON_PATH, 'r', encoding='utf-8') as f:
                candidates = json.load(f)
            # Ensure match_score is int
            for c in candidates:
                c['match_score'] = int(float(c.get('match_score', 0) or 0))
            return candidates
        except (json.JSONDecodeError, IOError):
            pass

    # Fallback to CSV
    if not os.path.isfile(CSV_PATH):
        return []
    candidates = []
    try:
        with open(CSV_PATH, 'r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                row['match_score'] = int(float(row.get('match_score', 0) or 0))
                row['technical_score'] = int(float(row.get('technical_score', 0) or 0))
                row['experience_score'] = int(float(row.get('experience_score', 0) or 0))
                row['education_score'] = int(float(row.get('education_score', 0) or 0))
                row['cultural_fit_score'] = int(float(row.get('cultural_fit_score', 0) or 0))
                for key in ['strengths', 'missing_skills', 'key_highlights', 'red_flags', 'interview_questions', 'skills_found']:
                    row[key] = [s for s in row.get(key, '').split(' | ') if s]
                candidates.append(row)
    except Exception:
        return []
    return candidates


def get_ranked_candidates(candidates: Optional[list] = None) -> list:
    """Return candidates sorted by match_score descending."""
    if candidates is None:
        candidates = load_all_candidates()
    return sorted(candidates, key=lambda x: int(x.get('match_score', 0)), reverse=True)


def compute_percentile(candidate: dict, all_candidates: list) -> int:
    """Compute the candidate's percentile (0-100) among all candidates."""
    if not all_candidates or len(all_candidates) < 2:
        return 100
    score = int(candidate.get('match_score', 0))
    scores = [int(c.get('match_score', 0)) for c in all_candidates]
    below = sum(1 for s in scores if s < score)
    return round((below / len(scores)) * 100)


def clear_all_candidates():
    """Delete the CSV and JSON files to reset all evaluations."""
    for path in [CSV_PATH, JSON_PATH]:
        if os.path.isfile(path):
            os.remove(path)


def get_csv_path() -> str:
    """Return the CSV output path."""
    return CSV_PATH
