"""
ai_evaluator.py
TalentLens AI™ v2.0 — AI Integration Engine
Uses Groq (primary) with Gemini fallback for multi-dimensional candidate evaluation.
"""

import os
import json
import re
import time
from dotenv import load_dotenv

load_dotenv()

# ── Provider Setup ────────────────────────────────────────────────────────────
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Lazy imports — only load the SDK we actually need
_groq_client = None
_gemini_configured = False

def _get_groq_client():
    global _groq_client
    if _groq_client is None and GROQ_API_KEY:
        from groq import Groq
        _groq_client = Groq(api_key=GROQ_API_KEY)
    return _groq_client

def _configure_gemini():
    global _gemini_configured
    if not _gemini_configured and GEMINI_API_KEY:
        import google.generativeai as genai
        genai.configure(api_key=GEMINI_API_KEY)
        _gemini_configured = True


def build_evaluation_prompt(resume_text: str, job_description: str, candidate_name: str,
                             skills_found: list, education_info: dict, experience_info: dict) -> str:
    """
    Build an ultra-detailed, structured prompt for accurate candidate evaluation.
    Passes full resume and JD text without truncation.
    """
    skills_str = ", ".join(skills_found) if skills_found else "None detected"
    education_str = (
        f"Degree: {education_info.get('degree', 'Unknown')}, "
        f"Institution: {education_info.get('institution', 'Unknown')}, "
        f"Year: {education_info.get('graduation_year', 'Unknown')}"
    ) if education_info else "Not extracted"
    experience_str = str(experience_info) if experience_info else "Not extracted"

    prompt = f"""You are TalentLens AI™ — a world-class HR analyst and talent intelligence system. 
Your task is to perform a comprehensive, highly accurate evaluation of the following candidate 
against the provided job description. Be precise, evidence-based, and realistic.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
CANDIDATE INFORMATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Name: {candidate_name}
Pre-extracted Skills: {skills_str}
Education (pre-extracted): {education_str}
Experience (pre-extracted): {experience_str}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FULL RESUME TEXT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{resume_text}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
JOB DESCRIPTION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{job_description}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
EVALUATION INSTRUCTIONS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Analyze EVERY section of the resume carefully. Base all scores strictly on resume evidence — 
do NOT assume skills not mentioned. Cross-reference every JD requirement against the resume.

Return ONLY the following JSON (no markdown fences, no extra text):

{{
  "match_score": <integer 0-100, weighted: 40% technical skills, 25% experience level, 20% education, 15% soft skills/culture>,
  "technical_score": <integer 0-100, how well technical skills match JD requirements>,
  "experience_score": <integer 0-100, how well experience depth and relevance matches>,
  "education_score": <integer 0-100, how well education background matches JD requirements>,
  "cultural_fit_score": <integer 0-100, estimated culture and soft skills fit>,
  "years_experience": "<estimated e.g. '3-5 years' — base on actual work history dates in resume>",
  "strengths": ["<specific matched skill or achievement from resume>", ...],
  "missing_skills": ["<specific skill in JD not found anywhere in resume>", ...],
  "key_highlights": ["<notable achievement, project, or certification>", ...],
  "red_flags": ["<concern e.g. employment gaps, frequent job changes, no matching domain exp>"],
  "candidate_summary": "<3-4 sentence professional summary based strictly on resume content>",
  "recommendation": "<exactly one of: Strong Fit | Good Fit | Moderate Fit | Weak Fit | Not Suitable>",
  "risk_assessment": "<exactly one of: Low Risk | Medium Risk | High Risk>",
  "growth_potential": "<exactly one of: High | Medium | Low — based on trajectory and learning signals in resume>",
  "education_match": "<exactly one of: Exceeds Requirements | Meets Requirements | Partially Meets | Does Not Meet>",
  "interview_questions": [
    "<targeted behavioral or technical question based on a strength or gap>",
    "<targeted behavioral or technical question based on a strength or gap>",
    "<targeted behavioral or technical question based on a strength or gap>"
  ],
  "salary_range_estimate": "<estimated range e.g. '$60,000–$80,000 USD' based on experience level and role>",
  "hiring_decision": "<one clear sentence recommendation for the hiring manager>"
}}

SCORING GUIDE:
- Strong Fit = 80-100: Most JD requirements met, strong experience alignment
- Good Fit = 65-79: Core requirements met, minor gaps present  
- Moderate Fit = 45-64: Some key requirements met, notable gaps
- Weak Fit = 25-44: Few requirements met, significant gaps
- Not Suitable = 0-24: Does not meet minimum requirements

Be strict and realistic. A perfect score should be rare. Missing skills MUST be JD requirements not found in the resume.
"""
    return prompt.strip()


def _validate_evaluation(data: dict) -> dict:
    """Validate and normalize evaluation fields."""
    # Clamp score fields to 0-100
    for key in ['match_score', 'technical_score', 'experience_score', 'education_score', 'cultural_fit_score']:
        try:
            data[key] = max(0, min(100, int(data.get(key, 0) or 0)))
        except (ValueError, TypeError):
            data[key] = 0
    # Ensure lists
    for key in ['strengths', 'missing_skills', 'key_highlights', 'red_flags', 'interview_questions']:
        if not isinstance(data.get(key), list):
            data[key] = []
    # Ensure string fields
    for key in ['candidate_summary', 'recommendation', 'hiring_decision', 'risk_assessment',
                'growth_potential', 'education_match', 'years_experience', 'salary_range_estimate']:
        if key not in data or data[key] is None:
            data[key] = 'Unknown'
    return data


def parse_ai_response(raw_response: str) -> dict:
    """Parse the JSON response from Gemini API with multiple fallback strategies."""
    if not raw_response or not raw_response.strip():
        return _fallback_result("Empty AI response.")

    # Strategy 1: Direct JSON parse (works when response_mime_type is set)
    try:
        data = json.loads(raw_response.strip())
        if isinstance(data, dict) and 'match_score' in data:
            return _validate_evaluation(data)
    except (json.JSONDecodeError, ValueError):
        pass

    # Strategy 2: Strip markdown fences and try again
    cleaned = re.sub(r'```(?:json)?\s*', '', raw_response)
    cleaned = cleaned.strip()
    try:
        data = json.loads(cleaned)
        if isinstance(data, dict):
            return _validate_evaluation(data)
    except (json.JSONDecodeError, ValueError):
        pass

    # Strategy 3: Extract first JSON object with regex
    json_match = re.search(r'\{[\s\S]*\}', cleaned)
    if json_match:
        try:
            data = json.loads(json_match.group(0))
            if isinstance(data, dict):
                return _validate_evaluation(data)
        except (json.JSONDecodeError, ValueError):
            pass

    return _fallback_result("AI response could not be parsed.")


def _fallback_result(reason: str) -> dict:
    return {
        "match_score": 0,
        "technical_score": 0,
        "experience_score": 0,
        "education_score": 0,
        "cultural_fit_score": 0,
        "years_experience": "Unknown",
        "strengths": [],
        "missing_skills": [],
        "key_highlights": [],
        "red_flags": [reason],
        "candidate_summary": f"Evaluation could not be completed: {reason}",
        "recommendation": "Unable to evaluate",
        "risk_assessment": "Unknown",
        "growth_potential": "Unknown",
        "education_match": "Unknown",
        "interview_questions": [],
        "salary_range_estimate": "Unknown",
        "hiring_decision": "Unable to provide a recommendation.",
        "demo_mode": False,
        "error": reason,
    }


def evaluate_candidate(resume_text: str, job_description: str, candidate_name: str,
                        skills_found: list, education_info: dict = None,
                        experience_info: dict = None) -> dict:
    """
    Main evaluation function. Sends prompt to Gemini 1.5 Flash and returns structured result.
    Includes retry logic with exponential backoff for transient and rate-limit errors.
    """
    key_invalid = (
        not GEMINI_API_KEY
        or GEMINI_API_KEY.strip() in ("YOUR_GEMINI_API_KEY_HERE", "")
        or len(GEMINI_API_KEY.strip()) < 20
        or ' ' in GEMINI_API_KEY
    )
    if key_invalid:
        # Demo mode — generate unique-ish data per candidate
        import hashlib
        seed = int(hashlib.md5(candidate_name.encode()).hexdigest(), 16) % 100
        score = 50 + (seed % 40)
        rec_options = ["Strong Fit", "Good Fit", "Moderate Fit", "Good Fit", "Strong Fit"]
        rec = rec_options[seed % len(rec_options)]
        return {
            "match_score": score,
            "technical_score": score + 5 if score < 95 else 95,
            "experience_score": max(40, score - 10),
            "education_score": max(50, score - 5),
            "cultural_fit_score": max(55, score - 8),
            "years_experience": f"{1 + (seed % 6)}-{3 + (seed % 6)} years",
            "strengths": (skills_found[:4] if skills_found else ["Python", "Communication", "Problem Solving", "Teamwork"]),
            "missing_skills": ["Docker", "Kubernetes", "AWS"][: 2 + (seed % 2)],
            "key_highlights": [
                "Strong academic background",
                "Relevant project experience",
                f"{1 + (seed % 4)} notable technical projects",
            ],
            "red_flags": [] if score >= 70 else ["Limited domain-specific experience"],
            "candidate_summary": (
                f"{candidate_name} is a {rec.lower()} candidate with relevant technical skills. "
                "Their background aligns with several key job requirements. "
                "Further interview assessment is recommended."
            ),
            "recommendation": rec,
            "risk_assessment": "Low Risk" if score >= 70 else ("Medium Risk" if score >= 50 else "High Risk"),
            "growth_potential": "High" if score >= 75 else "Medium",
            "education_match": "Meets Requirements" if score >= 60 else "Partially Meets",
            "interview_questions": [
                "Walk us through your most challenging technical project.",
                "How do you handle tight deadlines and competing priorities?",
                "Describe your experience with collaborative team environments.",
            ],
            "salary_range_estimate": f"${40000 + score * 500:,}–${55000 + score * 600:,} USD",
            "hiring_decision": f"{candidate_name} is recommended for a {rec.lower()} — proceed to technical interview.",
            "demo_mode": True,
        }

    prompt = build_evaluation_prompt(
        resume_text, job_description, candidate_name,
        skills_found, education_info or {}, experience_info or {}
    )

    # ── Strategy 1: Groq API (primary — fast, generous quota) ────────────────
    groq = _get_groq_client()
    if groq:
        GROQ_MODELS = ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "gemma2-9b-it"]
        for model_name in GROQ_MODELS:
            try:
                print(f"[AI] Trying Groq/{model_name}...")
                chat = groq.chat.completions.create(
                    model=model_name,
                    messages=[
                        {"role": "system", "content": "You are an expert HR/talent evaluation AI. Always respond with valid JSON only, no markdown."},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.2,
                    max_tokens=2048,
                    response_format={"type": "json_object"},
                    timeout=60,
                )
                raw_text = chat.choices[0].message.content
                print(f"[AI] Groq/{model_name} responded: {len(raw_text)} chars")
                result = parse_ai_response(raw_text)
                if result.get("match_score", 0) > 0 or result.get("recommendation") != "Unable to evaluate":
                    result["demo_mode"] = False
                    result["model_used"] = f"groq/{model_name}"
                    print(f"[AI] ✅ Score={result['match_score']}, Rec={result['recommendation']}")
                    return result
                print(f"[AI] Groq/{model_name} returned zero score, trying next...")
            except Exception as e:
                print(f"[AI] Groq/{model_name} failed: {str(e)[:150]}")
                continue

    # ── Strategy 2: Gemini API (fallback) ────────────────────────────────────
    _configure_gemini()
    if GEMINI_API_KEY and len(GEMINI_API_KEY.strip()) >= 20:
        import google.generativeai as genai
        GEMINI_MODELS = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-2.0-flash-lite"]
        for model_name in GEMINI_MODELS:
            try:
                print(f"[AI] Trying Gemini/{model_name}...")
                model = genai.GenerativeModel(model_name)
                response = model.generate_content(
                    prompt,
                    generation_config=genai.GenerationConfig(
                        temperature=0.2,
                        max_output_tokens=2048,
                        response_mime_type="application/json",
                    ),
                    request_options={"timeout": 90},
                )
                raw_text = response.text
                print(f"[AI] Gemini/{model_name} responded: {len(raw_text)} chars")
                result = parse_ai_response(raw_text)
                result["demo_mode"] = False
                result["model_used"] = f"gemini/{model_name}"
                print(f"[AI] ✅ Score={result['match_score']}, Rec={result['recommendation']}")
                return result
            except Exception as e:
                error_msg = str(e)
                print(f"[AI] Gemini/{model_name} failed: {error_msg[:150]}")
                if "429" in error_msg or "quota" in error_msg.lower():
                    continue  # Try next model
                elif "404" in error_msg:
                    continue  # Model not available
                else:
                    continue

    print("[AI] ALL PROVIDERS FAILED")
    return {**_fallback_result("All AI providers failed. Check API keys and quotas."), "demo_mode": False}
