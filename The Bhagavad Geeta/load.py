import re
from pypdf import PdfReader

READABLE = re.compile(r"[A-Za-z0-9.,;:!?'\"()\-’“”–—]+")

def load_pdf(path):
    reader = PdfReader(path)
    lines = []
    for page in reader.pages:
        text = page.extract_text() or ""
        for line in text.split("\n"):
            words = [w for w in line.split() if READABLE.fullmatch(w)]
            if words:
                lines.append(" ".join(words))
    return "\n".join(lines)