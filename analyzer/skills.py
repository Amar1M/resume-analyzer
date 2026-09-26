"""Skill keyword dictionary used by the analyzer.

Add/remove skills here and the whole app (scoring + job matching)
updates automatically - no other code change needed.
"""

SKILL_CATEGORIES = {
    "Programming": [
        "python", "java", "c", "c++", "c#", "javascript", "typescript",
        "php", "kotlin", "swift", "r", "go", "sql", "html", "css",
    ],
    "Web Frameworks": [
        "react", "angular", "vue", "node.js", "express", "django", "flask",
        "spring boot", "laravel", "bootstrap", "tailwind css",
    ],
    "Databases": [
        "mysql", "postgresql", "mongodb", "sqlite", "oracle", "redis", "firebase",
    ],
    "Data Science / AI-ML": [
        "machine learning", "deep learning", "nlp", "pandas", "numpy",
        "scikit-learn", "tensorflow", "keras", "pytorch", "opencv",
        "data analysis", "power bi", "tableau",
    ],
    "Cloud & DevOps": [
        "aws", "azure", "gcp", "docker", "kubernetes", "git", "github",
        "jenkins", "linux", "ci/cd",
    ],
    "Soft Skills": [
        "communication", "teamwork", "leadership", "problem solving",
        "time management",
    ],
}

# Flat list of every skill (used for matching)
ALL_SKILLS = [s for skills in SKILL_CATEGORIES.values() for s in skills]
