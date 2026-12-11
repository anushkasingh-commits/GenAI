# clean.py
# Purpose: Step 2 - Clean. Fix spaces and odd characters, remove page numbers,
# remove headers/footers that repeat on many pages, and remove duplicate lines.

import re
import unicodedata
from collections import Counter

PAGE_NUMBER_PATTERN = re.compile(r"^(page\s*)?\d+(\s*(of|/)\s*\d+)?$", re.IGNORECASE)


def normalize(text):
    text = unicodedata.normalize("NFKC", text)  # fix odd characters
    text = text.replace("-\n", "")              # join words split at a line end
    return text


def clean_pages(pages):
    # Step A: normalize every page
    pages = [{"page": p["page"], "text": normalize(p["text"])} for p in pages]

    # Step B: find lines that appear on many pages (headers and footers)
    line_counts = Counter()
    for page in pages:
        unique_lines = set(line.strip() for line in page["text"].splitlines() if line.strip())
        for line in unique_lines:
            line_counts[line] += 1
    min_pages = max(3, len(pages) // 2)
    repeated = set(line for line, count in line_counts.items() if count >= min_pages)

    # Step C: remove headers, page numbers and duplicate lines
    seen = set()
    cleaned = []
    for page in pages:
        kept = []
        for line in page["text"].splitlines():
            line = line.strip()
            if not line:
                continue
            if line in repeated:                    # header or footer
                continue
            if PAGE_NUMBER_PATTERN.match(line):     # page number
                continue
            if line in seen and len(line) > 30:     # duplicate text
                continue
            seen.add(line)
            kept.append(line)

        # Step D: join the lines and collapse extra spaces
        text = re.sub(r"\s+", " ", " ".join(kept)).strip()
        if text:
            cleaned.append({"page": page["page"], "text": text})
    return cleaned


if __name__ == "__main__":
    from load import load_pdf, PDF_PATH
    pages = clean_pages(load_pdf(PDF_PATH))
    print("STEP 2 - CLEAN")
    print("Pages after cleaning:", len(pages))
    print("First 300 characters of page 1:")
    print(pages[0]["text"][:300])