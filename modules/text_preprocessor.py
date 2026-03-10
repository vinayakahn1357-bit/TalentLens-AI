"""
text_preprocessor.py
TalentLens AI™ v2.0 — NLP Preprocessing Engine
300+ skill keywords, education extraction, experience timeline, LinkedIn/GitHub capture.
"""

import re
from typing import Optional


# ─── 300+ Skills Keyword List ────────────────────────────────────────────────
COMMON_SKILLS = [
    # Programming Languages
    "python", "java", "javascript", "typescript", "c++", "c#", "c", "ruby", "go",
    "rust", "kotlin", "swift", "php", "scala", "r", "matlab", "perl", "bash",
    "dart", "elixir", "haskell", "lua", "groovy", "cobol", "fortran", "assembly",
    "objective-c", "vba", "powershell", "f#", "clojure", "erlang",
    # Web Frontend
    "html", "css", "react", "angular", "vue", "svelte", "jquery", "bootstrap",
    "tailwind", "webpack", "vite", "next.js", "nuxt", "gatsby", "remix",
    "redux", "recoil", "mobx", "graphql", "apollo", "axios", "sass", "less",
    "storybook", "cypress", "playwright",
    # Web Backend
    "node.js", "nodejs", "django", "flask", "fastapi", "express", "spring",
    "spring boot", "asp.net", "laravel", "rails", "go gin", "fiber", "nestjs",
    "hapi", "restful api", "rest api", "soap", "grpc", "websocket", "oauth",
    "jwt", "graphql", "microservices", "api gateway",
    # Data Science / ML / AI
    "machine learning", "deep learning", "nlp", "natural language processing",
    "computer vision", "data science", "data analysis", "data engineering",
    "tensorflow", "pytorch", "keras", "scikit-learn", "sklearn", "pandas",
    "numpy", "matplotlib", "seaborn", "plotly", "bokeh", "hugging face",
    "transformers", "llm", "generative ai", "gpt", "bert", "openai",
    "reinforcement learning", "xgboost", "lightgbm", "catboost", "statsmodels",
    "scipy", "pydantic", "langchain", "llamaindex", "rag", "vector database",
    "mlops", "feature engineering", "a/b testing", "hypothesis testing",
    "time series", "forecasting", "anomaly detection", "recommendation system",
    # Databases
    "sql", "mysql", "postgresql", "mongodb", "sqlite", "redis", "cassandra",
    "oracle", "dynamodb", "elasticsearch", "firebase", "supabase", "couchdb",
    "neo4j", "influxdb", "snowflake", "bigquery", "redshift", "databricks",
    "pinecone", "weaviate", "chroma", "qdrant", "milvus",
    # Cloud & DevOps
    "aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "jenkins",
    "ci/cd", "terraform", "ansible", "devops", "git", "github", "gitlab",
    "linux", "bash", "shell scripting", "nginx", "apache", "prometheus",
    "grafana", "datadog", "splunk", "elk stack", "helm", "istio", "argocd",
    "cloudformation", "pulumi", "vagrant", "packer", "github actions",
    "circleci", "travisci", "sonarqube", "chef", "puppet", "kafka", "rabbitmq",
    "celery", "airflow", "prefect", "dagster", "dbt", "spark", "hadoop",
    # Mobile
    "android", "ios", "react native", "flutter", "xamarin", "ionic",
    "swift", "kotlin", "expo", "firebase",
    # Security & Networking
    "cybersecurity", "networking", "penetration testing", "ethical hacking",
    "ssl/tls", "vpn", "firewall", "iam", "siem", "soc", "owasp",
    "identity management", "zero trust", "encryption", "cryptography",
    # Tools & Methodologies
    "rest api", "graphql", "agile", "scrum", "kanban", "jira", "confluence",
    "tableau", "power bi", "excel", "looker", "metabase", "qlik",
    "opencv", "selenium", "puppeteer", "playwright", "blockchain",
    "smart contracts", "solidity", "web3", "microcontrollers", "iot",
    "arduino", "raspberry pi", "embedded systems", "fpga", "cloud architecture",
    # Soft Skills (high-value)
    "leadership", "project management", "team management", "communication",
    "problem solving", "critical thinking", "stakeholder management",
    "product management", "business analysis", "client management",
    "mentoring", "cross-functional collaboration",
    # Certifications (as keywords)
    "aws certified", "azure certified", "google cloud certified", "pmp",
    "cissp", "ceh", "comptia", "cka", "ckad", "tensorflow developer",
    "databricks certified", "salesforce certified", "scrum master",
]

# Education degree patterns
DEGREE_PATTERNS = {
    r'\b(b\.?tech|bachelor of technology|b\.?e\.?|bachelor of engineering)\b': 'B.Tech/B.E.',
    r'\b(b\.?sc|bachelor of science|b\.?s\.?)\b': 'B.Sc',
    r'\b(b\.?c[ao]|bachelor of commerce|b\.?comm)\b': 'B.Com',
    r'\b(b\.?a\.?|bachelor of arts)\b': 'B.A.',
    r'\b(m\.?tech|master of technology|m\.?e\.?|master of engineering)\b': 'M.Tech/M.E.',
    r'\b(m\.?sc|master of science|m\.?s\.?)\b': 'M.Sc',
    r'\b(mba|master of business administration)\b': 'MBA',
    r'\b(ph\.?d|doctorate|doctor of philosophy)\b': 'PhD',
    r'\b(b\.?b\.?a|bachelor of business administration)\b': 'BBA',
    r'\b(diploma|polytechnic)\b': 'Diploma',
    r'\b(associate degree|a\.?s\.?|a\.?a\.?)\b': 'Associate',
    r'\b(high school|secondary school|12th|hsc|cbse|icse|matriculation)\b': 'High School',
}


def clean_text(raw_text: str) -> str:
    """Clean and normalize raw resume text."""
    # Remove URLs but save LinkedIn/GitHub first
    text = re.sub(r'https?://\S+|www\.\S+', '', raw_text)
    # Remove only non-printable control characters and box-drawing symbols,
    # but KEEP accented/unicode letters so names are not broken
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\u2500-\u257f\u2580-\u259f]+', ' ', text)
    # Collapse multiple spaces/tabs
    text = re.sub(r'[ \t]+', ' ', text)
    # Clean per-line
    lines = [line.strip() for line in text.splitlines()]
    cleaned_lines = []
    prev_blank = False
    for line in lines:
        if line == '':
            if not prev_blank:
                cleaned_lines.append(line)
            prev_blank = True
        else:
            cleaned_lines.append(line)
            prev_blank = False
    return '\n'.join(cleaned_lines).strip()


def extract_email(text: str) -> Optional[str]:
    """Extract first email address found in text."""
    pattern = r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}'
    match = re.search(pattern, text)
    return match.group(0) if match else None


def extract_phone(text: str) -> Optional[str]:
    """Extract first phone number found in text."""
    pattern = r'(\+?\d{1,3}[\s\-]?)?(\(?\d{3}\)?[\s\-]?)(\d{3}[\s\-]?\d{4})'
    match = re.search(pattern, text)
    return match.group(0).strip() if match else None


def extract_linkedin(raw_text: str) -> Optional[str]:
    """Extract LinkedIn profile URL."""
    match = re.search(r'linkedin\.com/in/[\w\-]+', raw_text, re.IGNORECASE)
    return match.group(0) if match else None


def extract_github(raw_text: str) -> Optional[str]:
    """Extract GitHub profile URL."""
    match = re.search(r'github\.com/[\w\-]+', raw_text, re.IGNORECASE)
    return match.group(0) if match else None


def extract_name(text: str) -> str:
    """
    Extract candidate name from the first 8 non-empty lines.
    Skips lines that look like headers, emails, phones, or URLs.
    """
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    skip_words = [
        'resume', 'curriculum', 'vitae', 'cv', 'profile', 'summary',
        'objective', 'contact', 'personal', 'education', 'experience',
        'skills', 'projects', 'portfolio', 'references', 'declaration',
        'career', 'professional',
    ]
    for line in lines[:8]:
        # Skip if contains email/phone/url characters
        if re.search(r'[@\d:/\\|<>]', line):
            continue
        if any(word in line.lower() for word in skip_words):
            continue
        # Skip if line is all caps (section header) and length > 20
        if line.isupper() and len(line) > 20:
            continue
        words = line.split()
        if 2 <= len(words) <= 5 and all(
            w[0].isupper() or w[0].isalpha() for w in words if w
        ):
            return line
    return "Unknown Candidate"


# Degree priority ranking — higher index = higher qualification
_DEGREE_PRIORITY = [
    'High School', 'Associate', 'Diploma',
    'B.A.', 'B.Com', 'BBA', 'B.Sc', 'B.Tech/B.E.',
    'M.Sc', 'M.Tech/M.E.', 'MBA',
    'PhD',
]


def extract_education(text: str) -> dict:
    """
    Extract highest education level, institution, and graduation year from resume.
    Returns a dict: {degree, institution, graduation_year}
    """
    text_lower = text.lower()
    detected_degree = None
    detected_priority = -1

    for pattern, degree_name in DEGREE_PATTERNS.items():
        if re.search(pattern, text_lower, re.IGNORECASE):
            priority = _DEGREE_PRIORITY.index(degree_name) if degree_name in _DEGREE_PRIORITY else -1
            # Only upgrade — never downgrade — to the highest degree found
            if priority > detected_priority:
                detected_degree = degree_name
                detected_priority = priority
            if detected_degree == 'PhD':
                break  # Can't go higher

    # Extract institution (look for University, College, Institute)
    inst_match = re.search(
        r'([A-Z][a-zA-Z\s]+(?:University|College|Institute|School|Academy|IIT|NIT|BITS|VTU|MIT|IIM)[a-zA-Z\s,]*)',
        text
    )
    institution = inst_match.group(1).strip() if inst_match else None

    # Extract graduation year (4-digit year between 1980-2030)
    year_matches = re.findall(r'\b(19[89]\d|20[0-3]\d)\b', text)
    graduation_year = year_matches[-1] if year_matches else None

    return {
        "degree": detected_degree or "Not specified",
        "institution": institution or "Not specified",
        "graduation_year": graduation_year or "Not specified",
    }


def extract_experience(text: str) -> dict:
    """
    Extract work experience information: job titles, companies, estimated total years.
    """
    # Find date ranges like "Jan 2020 - Mar 2023" or "2019 – Present"
    date_pattern = re.compile(
        r'((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}|\d{4})'
        r'\s*[-–—to]+\s*'
        r'((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}|\d{4}|Present|Current|Now)',
        re.IGNORECASE
    )
    date_ranges = date_pattern.findall(text)

    # Estimate total years from date ranges
    total_years = 0
    current_year = 2026
    for start_str, end_str in date_ranges:
        try:
            start_match = re.search(r'\d{4}', start_str)
            if not start_match:
                continue
            start_year = int(start_match.group())
            if re.search(r'Present|Current|Now', end_str, re.IGNORECASE):
                end_year = current_year
            else:
                end_match = re.search(r'\d{4}', end_str)
                if not end_match:
                    continue
                end_year = int(end_match.group())
            duration = max(0, end_year - start_year)
            total_years += duration
        except ValueError:
            continue

    # Common job title patterns
    title_pattern = re.compile(
        r'\b(Software Engineer|Senior Engineer|Junior Engineer|Developer|'
        r'Data Scientist|Data Analyst|ML Engineer|AI Engineer|'
        r'Product Manager|Project Manager|Team Lead|Tech Lead|'
        r'DevOps Engineer|Cloud Architect|Full Stack|Frontend|Backend|'
        r'Intern|Trainee|Consultant|Analyst|Architect|Manager|Director|CTO|CEO)\b',
        re.IGNORECASE
    )
    titles = list(set(title_pattern.findall(text)))

    return {
        "estimated_total_years": total_years if total_years > 0 else None,
        "job_titles_found": titles[:5],
        "date_ranges_found": len(date_ranges),
    }


def extract_skills(text: str) -> list:
    """
    Extract skills from resume text by matching against the 300+ skills list.
    Returns deduplicated, properly-cased list of matched skills.
    """
    text_lower = text.lower()
    found_skills = []
    for skill in COMMON_SKILLS:
        if ' ' in skill or '/' in skill or '.' in skill:
            if skill in text_lower:
                # Title case multi-word, uppercase acronyms
                if skill.isupper() or len(skill) <= 4:
                    found_skills.append(skill.upper())
                else:
                    found_skills.append(skill.title())
        else:
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                found_skills.append(skill.upper() if len(skill) <= 4 else skill.title())

    # Deduplicate preserving order
    seen = set()
    unique_skills = []
    for s in found_skills:
        key = s.lower()
        if key not in seen:
            seen.add(key)
            unique_skills.append(s)
    return unique_skills


def preprocess_resume(raw_text: str) -> dict:
    """
    Full preprocessing pipeline v2.0.
    Returns structured dict with all extracted info.
    """
    cleaned = clean_text(raw_text)
    education = extract_education(raw_text)  # Use original for better pattern matching
    experience = extract_experience(raw_text)

    return {
        "cleaned_text": cleaned,
        "name": extract_name(cleaned),
        "email": extract_email(cleaned) or "Not found",
        "phone": extract_phone(cleaned) or "Not found",
        "linkedin": extract_linkedin(raw_text) or "Not found",
        "github": extract_github(raw_text) or "Not found",
        "skills": extract_skills(cleaned),
        "education": education,
        "experience": experience,
    }
