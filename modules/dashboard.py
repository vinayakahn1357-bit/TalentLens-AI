"""
dashboard.py
TalentLens AI™ v2.0 — Dashboard Analytics Engine
Richer analytics: risk breakdown, hiring funnel, skill demand heatmap, percentile ranking, cultural fit avg.
"""

from modules.report_generator import load_all_candidates, get_ranked_candidates, compute_percentile
from collections import Counter


def get_dashboard_analytics() -> dict:
    """
    Build complete analytics data for the dashboard view v2.0.
    Returns a dict ready to be passed to the Jinja2 template.
    """
    candidates = load_all_candidates()
    ranked = get_ranked_candidates(candidates)

    empty = {
        "total_candidates": 0,
        "average_score": 0,
        "top_score": 0,
        "average_technical_score": 0,
        "average_experience_score": 0,
        "average_cultural_fit": 0,
        "ranked_candidates": [],
        "recommendation_distribution": {},
        "risk_distribution": {"Low Risk": 0, "Medium Risk": 0, "High Risk": 0},
        "growth_distribution": {"High": 0, "Medium": 0, "Low": 0},
        "skill_gap_data": {"labels": [], "required": [], "found": []},
        "score_chart_data": {"labels": [], "scores": [], "technical": [], "experience": []},
        "top_5": [],
        "strong_fit_count": 0,
        "hire_ready_count": 0,
    }

    if not candidates:
        return empty

    # ── Score Averages ──────────────────────────────────────────────────────────
    scores = [int(c.get("match_score", 0)) for c in candidates]
    tech_scores = [int(c.get("technical_score", 0) or 0) for c in candidates]
    exp_scores = [int(c.get("experience_score", 0) or 0) for c in candidates]
    cult_scores = [int(c.get("cultural_fit_score", 0) or 0) for c in candidates]

    average_score = round(sum(scores) / len(scores)) if scores else 0
    top_score = max(scores) if scores else 0
    avg_technical = round(sum(tech_scores) / len(tech_scores)) if tech_scores else 0
    avg_experience = round(sum(exp_scores) / len(exp_scores)) if exp_scores else 0
    avg_cultural = round(sum(cult_scores) / len(cult_scores)) if cult_scores else 0

    # ── Recommendation Distribution ─────────────────────────────────────────────
    rec_counts = Counter(c.get("recommendation", "Unknown") for c in candidates)

    # ── Risk Distribution ────────────────────────────────────────────────────────
    risk_counts = {"Low Risk": 0, "Medium Risk": 0, "High Risk": 0}
    for c in candidates:
        risk = c.get("risk_assessment", "Unknown")
        if risk in risk_counts:
            risk_counts[risk] += 1

    # ── Growth Distribution ──────────────────────────────────────────────────────
    growth_counts = {"High": 0, "Medium": 0, "Low": 0}
    for c in candidates:
        growth = c.get("growth_potential", "Unknown")
        if growth in growth_counts:
            growth_counts[growth] += 1

    # ── Hire-Ready Count (Strong Fit or Good Fit) ───────────────────────────────
    strong_fit_count = rec_counts.get("Strong Fit", 0)
    hire_ready_count = strong_fit_count + rec_counts.get("Good Fit", 0)

    # ── Score Chart (bar chart with multi-metric) ────────────────────────────────
    score_chart_labels = [c.get("candidate_name", "?")[:15] for c in ranked]
    score_chart_scores = [int(c.get("match_score", 0)) for c in ranked]
    score_chart_technical = [int(c.get("technical_score", 0) or 0) for c in ranked]
    score_chart_experience = [int(c.get("experience_score", 0) or 0) for c in ranked]

    # ── Top 5 with Percentiles ───────────────────────────────────────────────────
    top_5 = ranked[:5]
    for c in top_5:
        c["percentile"] = compute_percentile(c, candidates)

    # Also compute percentile for all candidates
    for c in ranked:
        if "percentile" not in c:
            c["percentile"] = compute_percentile(c, candidates)

    # ── Skill Gap (missing vs found) ─────────────────────────────────────────────
    all_missing = []
    all_found = []
    for c in candidates:
        missing = c.get("missing_skills", [])
        found = c.get("strengths", [])
        if isinstance(missing, list):
            all_missing.extend(missing)
        if isinstance(found, list):
            all_found.extend(found)

    top_missing = Counter(all_missing).most_common(8)
    top_found = Counter(all_found).most_common(8)

    # Build radar/bar data — union of top missing + found labels
    all_skill_labels = list({s for s, _ in top_missing + top_found})[:8]
    missing_dict = dict(top_missing)
    found_dict = dict(top_found)
    required_counts = [missing_dict.get(s, 0) + found_dict.get(s, 0) for s in all_skill_labels]
    found_counts = [found_dict.get(s, 0) for s in all_skill_labels]

    # ── Top Missing Skills for heatmap ───────────────────────────────────────────
    top_10_missing = [{"skill": s, "count": n} for s, n in Counter(all_missing).most_common(10)]

    return {
        "total_candidates": len(candidates),
        "average_score": average_score,
        "top_score": top_score,
        "average_technical_score": avg_technical,
        "average_experience_score": avg_experience,
        "average_cultural_fit": avg_cultural,
        "ranked_candidates": ranked,
        "recommendation_distribution": dict(rec_counts),
        "risk_distribution": risk_counts,
        "growth_distribution": growth_counts,
        "skill_gap_data": {
            "labels": all_skill_labels,
            "required": required_counts,
            "found": found_counts,
        },
        "score_chart_data": {
            "labels": score_chart_labels,
            "scores": score_chart_scores,
            "technical": score_chart_technical,
            "experience": score_chart_experience,
        },
        "top_5": top_5,
        "strong_fit_count": strong_fit_count,
        "hire_ready_count": hire_ready_count,
        "top_missing_skills": top_10_missing,
    }
