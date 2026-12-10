"""Resume Studio — local Flask resume review application."""
import os
import tempfile

from flask import Flask, flash, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename

from analyzer.parser import extract_text
from analyzer.scorer import analyze_resume

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or os.urandom(32)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def _allowed(filename: str) -> bool:
    return os.path.splitext(filename)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    uploaded = request.files.get("resume")
    if uploaded is None or not uploaded.filename:
        flash("Please choose a resume file first.")
        return redirect(url_for("home"))

    filename = secure_filename(uploaded.filename)
    if not filename or not _allowed(filename):
        flash("Unsupported file type. Please upload a PDF, DOCX, or TXT file.")
        return redirect(url_for("home"))

    temp_path = None
    try:
        suffix = os.path.splitext(filename)[1].lower()
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            temp_path = temp_file.name
            uploaded.save(temp_file)
        text = extract_text(temp_path)
        if not text.strip():
            flash("No readable text found. Scanned (image-only) PDFs need OCR.")
            return redirect(url_for("home"))
        job_description = request.form.get("job_description", "")[:12000]
        report = analyze_resume(text, job_description=job_description)
        report["filename"] = filename
        report["has_job_description"] = bool(job_description.strip())
        return render_template("result.html", r=report)
    except Exception:
        app.logger.exception("Resume parsing or analysis failed")
        flash("We couldn’t read that file. It may be damaged, encrypted, or in an unsupported format.")
        return redirect(url_for("home"))
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


@app.errorhandler(413)
def too_large(_error):
    flash("That file is larger than 5 MB. Please choose a smaller resume.")
    return redirect(url_for("home")), 302


if __name__ == "__main__":
    debug = os.environ.get("FLASK_DEBUG") == "1"
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=debug)
