"""
AI-Powered Resume Analyzer - Flask application
MCA Final Year Project (Starter Kit)

Run:  python3 app.py   ->  open http://localhost:5000
"""
import os

from flask import Flask, flash, redirect, render_template, request, url_for

from analyzer.parser import extract_text
from analyzer.scorer import analyze_resume

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)
app.secret_key = "change-this-secret-in-production"
app.config["UPLOAD_FOLDER"] = os.path.join(BASE_DIR, "uploads")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # limit uploads to 5 MB

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


def _allowed(filename: str) -> bool:
    """Check the file extension against our allow-list."""
    return os.path.splitext(filename)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/", methods=["GET"])
def home():
    """Landing page with the upload form."""
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    """Receive the uploaded resume, parse it and render the analysis report."""
    file = request.files.get("resume")

    # --- basic validation -------------------------------------------------
    if file is None or file.filename == "":
        flash("Please choose a resume file first.")
        return redirect(url_for("home"))
    if not _allowed(file.filename):
        flash("Unsupported file type. Please upload a PDF, DOCX or TXT file.")
        return redirect(url_for("home"))

    # --- save + extract text ----------------------------------------------
    save_path = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
    file.save(save_path)

    try:
        text = extract_text(save_path)
    except Exception as exc:  # corrupted / encrypted file etc.
        flash(f"Could not read that file: {exc}")
        return redirect(url_for("home"))

    if not text.strip():
        flash("No readable text found. Scanned (image-only) PDFs need OCR.")
        return redirect(url_for("home"))

    # --- analyze + render ---------------------------------------------------
    report = analyze_resume(text)
    report["filename"] = file.filename
    return render_template("result.html", r=report)


if __name__ == "__main__":
    # host="0.0.0.0" makes it reachable from other devices on your LAN too
    debug = os.environ.get("FLASK_DEBUG") == "1"
    app.run(host="0.0.0.0", port=5000, debug=debug)
