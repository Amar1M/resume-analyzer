# 🎯 Resume Analyzer — MCA Final Year Project (Starter Kit)

An **AI-powered Resume Analyzer & Job Matcher** web application.
Upload a resume → get an instant score, missing-skill gaps, improvement
suggestions, and a ranked list of matching jobs — **100% offline, on your Linux machine.**

> ✅ Tested and working on Linux (Python 3.13). No API keys, no internet needed at runtime.

---

## ✨ Features (v1.0)

| Module | What it does |
|---|---|
| 📄 Multi-format Parser | Extracts text from **PDF, DOCX and TXT** resumes |
| 🧩 Skill Extractor | Detects 60+ skills across 6 categories (word-boundary matching, so `c` ≠ `c++`) |
| 🧮 Resume Scorer | Rule-based score out of 100 (skills, sections, contact, formatting, action verbs, quantified results) |
| 💡 Suggestion Engine | Auto-generated improvement tips for every weakness found |
| 💼 Job Matcher | Ranks jobs by **skill-match %** and shows exactly which skills are missing |
| 🛡️ Validation | File-type allow-list, 5 MB size limit, friendly flash messages |

## 🛠️ Tech Stack

- **Backend:** Python 3 + Flask
- **Parsing:** `pypdf` (PDF), `python-docx` (DOCX)
- **NLP:** Regex-based rule engine (upgrade path: spaCy / ML model)
- **Frontend:** Jinja2 templates + vanilla CSS (fully offline, no CDNs)
- **OS:** Developed & tested on **Linux** 🐧

## 📁 Project Structure

```
resume-analyzer/
├── app.py                  # Flask routes (home + /analyze)
├── run.sh                  # One-command setup + run script
├── requirements.txt        # Flask, pypdf, python-docx
├── analyzer/
│   ├── parser.py           # PDF / DOCX / TXT text extraction
│   ├── skills.py           # Skill dictionary (edit freely)
│   ├── scorer.py           # Scoring rules + suggestions + job matching
│   └── jobs.json           # Sample job dataset (edit freely)
├── templates/              # index.html, result.html, base.html
├── static/style.css        # Stylesheet
└── samples/                # sample_resume.txt / .docx for testing
```

---

## 🐧 Setup on Linux

### Ubuntu / Debian / Linux Mint / Kali

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip
```

### Fedora / RHEL

```bash
sudo dnf install -y python3 python3-pip
```

### Arch / Manjaro

```bash
sudo pacman -S python python-pip
```

## ▶️ Run (2 ways)

### Way 1 — one command

```bash
cd resume-analyzer
chmod +x run.sh
./run.sh
```

### Way 2 — manual steps

```bash
cd resume-analyzer
python3 -m venv .venv          # create virtual environment
source .venv/bin/activate      # activate it
pip install -r requirements.txt
python app.py
```

Then open **http://localhost:5000** in your browser.

> Tip: run `FLASK_DEBUG=1 python app.py` while developing for auto-reload.

**Test it instantly:** upload `samples/sample_resume.txt` from the app →
you should get a report with score, skill chips and job matches.

---

## 🧮 How the Score Works (100 points)

| Criteria | Marks | Checks |
|---|---|---|
| Skills found | 30 | 12+ skills = full marks (proportional below) |
| Contact info | 10 | Email (5) + phone (5) |
| Standard sections | 16 | Education / Experience / Projects / Skills — 4 each |
| Length | 8 | 250–1000 words is ideal |
| Action verbs | 10 | developed, designed, implemented, optimized… |
| Quantified impact | 8 | Numbers & percentages ("improved by 40%") |
| Profile links | 6 | LinkedIn (3) + GitHub (3) |
| Bullet formatting | 12 | 5+ bullet points instead of paragraphs |

Verdicts: **80+ Excellent · 60–79 Good · 40–59 Needs Improvement · <40 Weak**

## 🔧 Easy Customizations (good for demos/viva)

- **Add skills:** edit `analyzer/skills.py` — nothing else to change.
- **Add jobs:** edit `analyzer/jobs.json` (title, company, required skills).
- **Change marks:** weights are at the top of `analyzer/scorer.py`.

## 🚀 Upgrade Roadmap (say this in your viva!)

1. **User accounts + MySQL/PostgreSQL** — store users, resumes, scores (use SQLAlchemy).
2. **Real ML matching** — TF-IDF / sentence-transformers embeddings instead of keyword overlap.
3. **OCR for scanned PDFs** — `pytesseract` + `pdf2image`.
4. **Recruiter portal** — post jobs, view ranked candidate lists.
5. **LLM-powered feedback** — send parsed text to an LLM API for human-like review.
6. **Deployment** — `gunicorn` + Nginx on a ₹300/month VPS, or Render/Railway free tier.

## 🩺 Troubleshooting (Linux)

| Problem | Fix |
|---|---|
| `externally-managed-environment` pip error | Use the venv steps above (never `sudo pip`) |
| `python3-venv` not found | `sudo apt install python3-venv` (Ubuntu) |
| Port 5000 already in use | `sudo lsof -i :5000` then `kill <PID>`, or change the port in `app.py` |
| "No readable text found" | Your PDF is a scanned image — needs OCR (roadmap item 3) |

## 🎤 Viva Quick Answers

- **Why Flask over Django?** Lightweight, minimal boilerplate — easier to explain every line; Django fits if you need built-in admin/auth.
- **Why rule-based scoring first?** Deterministic, explainable and offline; ML/LLM is layered on top in v2 — shows you understand both approaches.
- **How is text extracted?** `pypdf` walks PDF pages; `python-docx` reads paragraphs *and* tables of DOCX.
- **How does matching avoid false positives?** Word-boundary regex with `+#` guards, so `c` won't match `basic` and `java` won't match `javascript`.

---

*Made for an MCA final-year submission — build, demo, and explain it with confidence!* 🎓
