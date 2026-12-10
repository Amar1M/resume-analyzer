"""Rule-based resume analysis: score, skill extraction, suggestions, job matching.

Scoring rubric (total = 100):
    30  Skills found        (12+ skills = full marks, proportional below that)
    10  Contact info        (email 5 + phone 5)
    16  Standard sections   (education / experience / projects / skills, 4 each)
     8  Resume length       (250-1000 words is ideal)
    10  Action verbs        (developed, designed, implemented...)
     8  Quantified results  (numbers, percentages)
     6  Profile links       (LinkedIn 3 + GitHub 3)
    12  Bullet formatting   (5+ bullet points)
"""
import json
import os
import re

from analyzer.skills import ALL_SKILLS, SKILL_CATEGORIES

JOBS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jobs.json")

SECTION_KEYWORDS = {
    "education": ["education", "academic", "qualification", "university",
                  "college", "cgpa", "degree", "b.tech", "mca", "bca"],
    "experience": ["experience", "employment", "internship", "intern", "work history"],
    "projects": ["project"],
    "skills": ["technical skills", "skills", "technologies", "tools"],
}

ACTION_VERBS = [
    "developed", "designed", "implemented", "built", "created", "led",
    "managed", "optimized", "automated", "deployed", "tested", "improved",
    "reduced", "increased", "analyzed", "delivered", "integrated", "configured",
]

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"(\+?\d[\d\s\-()]{8,}\d)")
NUMBER_RE = re.compile(r"\d+")
BULLET_RE = re.compile(r"(?m)^\s*[-*\u2022\u25aa]")

# Compiled regex cache so each skill is compiled only once
_PATTERNS = {}


def _skill_pattern(skill: str) -> re.Pattern:
    """Word-boundary regex so 'c' does not match inside 'basic' or 'c++'."""
    if skill not in _PATTERNS:
        escaped = re.escape(skill)
        head = r"(?<![a-zA-Z0-9+#])" if skill[0].isalnum() else ""
        tail = r"(?![a-zA-Z0-9+#])" if skill[-1].isalnum() else r"(?![a-zA-Z0-9])"
        _PATTERNS[skill] = re.compile(head + escaped + tail, re.IGNORECASE)
    return _PATTERNS[skill]


def _find_skills(text: str) -> list:
    return [s for s in ALL_SKILLS if _skill_pattern(s).search(text)]


def _verdict(score: int) -> str:
    if score >= 80:
        return "Excellent"
    if score >= 60:
        return "Good"
    if score >= 40:
        return "Needs Improvement"
    return "Weak"


def _suggestions(checks: dict, found_count: int, word_count: int, missing: list) -> list:
    """Human-readable tips for everything the resume is missing."""
    tips = []
    if not checks["email"]:
        tips.append("Add a professional email address at the top of your resume.")
    if not checks["phone"]:
        tips.append("Add a phone number with country code (e.g., +91-9876543210).")
    if not checks["education"]:
        tips.append("Add an 'Education' section with your degree, college and year.")
    if not checks["experience"]:
        tips.append("Add internships/freelance work under an 'Experience' heading.")
    if not checks["projects"]:
        tips.append("Add a 'Projects' section - recruiters love mini-project details.")
    if not checks["skills"]:
        tips.append("Add a clear 'Technical Skills' section with grouped keywords.")
    if not checks["linkedin"] or not checks["github"]:
        tips.append("Include your LinkedIn and GitHub profile links in the header.")
    if word_count < 250:
        tips.append(f"Resume looks thin at {word_count} words - expand projects and achievements (aim for 250-600).")
    elif word_count > 1000:
        tips.append(f"Resume is long ({word_count} words) - trim it to 1-2 pages for fresher roles.")
    if not checks["bullets"]:
        tips.append("Use bullet points (starting with '-' or '.') instead of long paragraphs.")
    if not checks["quantified"]:
        tips.append("Quantify your impact, e.g., 'reduced load time by 40%' or 'used by 200 students'.")
    if found_count < 8:
        tips.append("Recruiters search resumes by keywords. If you genuinely know them, add skills like: "
                    + ", ".join(missing[:6]) + ".")
    return tips


def match_jobs(found_skills: list, top: int = 6) -> list:
    """Rank sample jobs by percentage of required skills the resume already has."""
    with open(JOBS_FILE, encoding="utf-8") as fh:
        jobs = json.load(fh)

    found_set = set(found_skills)
    results = []
    for job in jobs:
        required = job["required"]
        matched = [s for s in required if s in found_set]
        missing = [s for s in required if s not in found_set]
        pct = round(100 * len(matched) / len(required))
        results.append({**job, "matched": matched, "missing": missing, "match": pct})

    results.sort(key=lambda j: j["match"], reverse=True)
    return results[:top]


def analyze_resume(text: str, job_description: str = "") -> dict:
    """Analyze resume text and optionally tailor keyword guidance to a job description."""
    text_lower = text.lower()
    word_count = len(re.findall(r"[a-zA-Z]+", text))

    # ---- skills ----------------------------------------------------------
    found = _find_skills(text_lower)
    found_set = set(found)
    missing = [s for s in ALL_SKILLS if s not in found_set]
    by_category = {cat: [s for s in skills if s in found_set]
                   for cat, skills in SKILL_CATEGORIES.items()}

    # ---- rule checks -------------------------------------------------------
    has_email = bool(EMAIL_RE.search(text))
    has_phone = bool(PHONE_RE.search(text))
    sections = {name: any(k in text_lower for k in kws)
                for name, kws in SECTION_KEYWORDS.items()}
    has_linkedin = "linkedin" in text_lower
    has_github = "github" in text_lower
    bullets = len(BULLET_RE.findall(text))
    verbs = sum(1 for v in ACTION_VERBS if v in text_lower)
    numbers = len(NUMBER_RE.findall(text))

    checks = {
        "email": has_email,
        "phone": has_phone,
        "linkedin": has_linkedin,
        "github": has_github,
        "bullets": bullets >= 5,
        "quantified": numbers >= 5,
        "length_ok": 250 <= word_count <= 1000,
        **sections,
    }

    # ---- score -------------------------------------------------------------
    score = 0
    score += round(min(len(found) / 12, 1) * 30)                 # skills          /30
    score += (5 if has_email else 0) + (5 if has_phone else 0)   # contact         /10
    score += sum(4 for ok in sections.values() if ok)            # sections        /16
    if 250 <= word_count <= 1000:
        score += 8                                               # length          /8
    elif word_count >= 150:
        score += 5
    elif word_count >= 80:
        score += 3
    score += min(verbs, 5) * 2                                   # action verbs    /10
    score += 8 if numbers >= 5 else (5 if numbers >= 2 else 0)   # numbers         /8
    score += (3 if has_linkedin else 0) + (3 if has_github else 0)  # links        /6
    if bullets >= 5:
        score += 12                                              # formatting      /12
    elif bullets >= 2:
        score += 8
    elif bullets == 1:
        score += 4
    score = min(score, 100)

    # Match the resume against a pasted employer description using known skills.
    target_skills = _find_skills(job_description) if job_description.strip() else []
    target_matched = [skill for skill in target_skills if skill in found_set]
    target_missing = [skill for skill in target_skills if skill not in found_set]
    target_match = round(100 * len(target_matched) / len(target_skills)) if target_skills else None

    # Build an honest draft shell from source text. It preserves the original
    # resume verbatim and only promotes skills already found in the source.
    tailored_resume = ""
    if job_description.strip():
        aligned = ", ".join(target_matched) if target_matched else "No matching listed skills detected"
        tailored_resume = ("TARGET ROLE: Add the exact role title from the job posting\\n\\n"
            "PROFILE / SUMMARY\\nRewrite this section for the target role using only your real experience and achievements.\\n\\n"
            f"RELEVANT SKILLS ALREADY IN YOUR RESUME\\n{aligned}\\n\\n"
            "EXPERIENCE, PROJECTS & EDUCATION\\n"
            "Keep your original evidence below. Reorder relevant bullets for this role and quantify impact where accurate.\\n\\n"
            + text.strip())

    return {
        "target_skills": target_skills,
        "target_matched": target_matched,
        "target_missing": target_missing,
        "target_match": target_match,
        "tailored_resume": tailored_resume,
        "score": score,
        "verdict": _verdict(score),
        "word_count": word_count,
        "found_skills": found,
        "missing_skills": missing,
        "skill_categories": by_category,
        "checks": checks,
        "suggestions": _suggestions(checks, len(found), word_count, missing),
        "jobs": match_jobs(found),
    }
