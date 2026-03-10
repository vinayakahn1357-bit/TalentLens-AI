# TalentLens AI™ — Intelligent Candidate Evaluation Platform

> AI-powered resume analysis and candidate scoring system for HR recruiters.

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Your Gemini API Key
Edit `.env` and replace `YOUR_GEMINI_API_KEY_HERE`:
```
GEMINI_API_KEY=your_actual_key_here
```
Get a free key at: https://aistudio.google.com/app/apikey

### 3. Run the App
```bash
python main.py
```

Open your browser at: **http://localhost:5000**

---

## 📁 Project Structure

```
TalentLens_AI/
├── main.py                  ← Flask app (all routes)
├── .env                     ← API key (DO NOT commit)
├── requirements.txt
├── modules/
│   ├── resume_parser.py     ← PDF/DOCX/TXT extraction
│   ├── text_preprocessor.py ← NLP cleaning + regex extraction  
│   ├── ai_evaluator.py      ← Gemini API evaluation engine
│   ├── report_generator.py  ← Scorecard builder + CSV export
│   └── dashboard.py         ← Analytics data preparation
├── templates/
│   ├── base.html            ← Layout with navbar
│   ├── index.html           ← Upload page
│   └── dashboard.html       ← Analytics dashboard
├── static/
│   ├── css/style.css        ← Dark premium UI styles
│   └── js/main.js           ← Drag-drop + interactivity
├── uploads/                 ← Temp resume storage (auto-cleared)
├── output/
│   └── candidate_scores.csv ← Evaluation results
└── dataset/
    ├── resumes/             ← Sample resumes (add your own)
    └── jd_samples/          ← Sample job descriptions
```

---

## 👥 Team Module Division

| Member | Role | File |
|--------|------|------|
| Member 1 | Resume Parser | `modules/resume_parser.py` |
| Member 2 | NLP Preprocessing | `modules/text_preprocessor.py` |
| Member 3 | AI Integration | `modules/ai_evaluator.py` |
| Member 4 | Scorecard & CSV | `modules/report_generator.py` |
| Member 5 | Dashboard | `modules/dashboard.py` |

---

## 🎯 Features

- ✅ Upload PDF, DOCX, TXT resumes (drag & drop)
- ✅ Manual or file-based Job Description input
- ✅ AI-powered skill match scoring (0–100%)
- ✅ Strengths, missing skills, and recommendation
- ✅ Candidate ranking and comparison
- ✅ Skill gap radar chart
- ✅ CSV export of all evaluations
- ✅ Demo mode (works without API key for testing)

---

## ⚙️ Demo Mode

If no API key is set, the app runs in **Demo Mode** — evaluations use realistic sample data so you can test the full UI flow without an API key.
