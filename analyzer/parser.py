"""Extract raw text from PDF / DOCX / TXT resumes."""
import os


def extract_text(path: str) -> str:
    """Return all readable text from a resume file, based on its extension."""
    ext = os.path.splitext(path)[1].lower()

    if ext == ".pdf":
        return _from_pdf(path)
    if ext == ".docx":
        return _from_docx(path)
    if ext == ".txt":
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            return fh.read()

    raise ValueError(f"Unsupported file type: {ext}")


def _from_pdf(path: str) -> str:
    """Concatenate text from every page of the PDF."""
    from pypdf import PdfReader  # imported lazily so TXT works without it

    reader = PdfReader(path)
    return "\n".join((page.extract_text() or "") for page in reader.pages)


def _from_docx(path: str) -> str:
    """Read paragraphs AND tables (skills are often inside tables)."""
    import docx

    document = docx.Document(path)
    parts = [p.text for p in document.paragraphs]
    for table in document.tables:
        for row in table.rows:
            parts.extend(cell.text for cell in row.cells)
    return "\n".join(parts)
