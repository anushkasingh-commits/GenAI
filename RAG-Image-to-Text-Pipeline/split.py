# split.py
# Purpose: Step 3 - Semantic Chunking. Split each page into sentences, then start a
# new chunk when the meaning changes (low similarity between neighbouring sentences).
# Each chunk keeps its page number, so we can cite pages later.

import re
import numpy as np
from embed import get_model

SIMILARITY_LIMIT = 0.4   # below this, we start a new chunk
MAX_SENTENCES = 8        # never put more than 8 sentences in one chunk


def split_sentences(text):
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [p.strip() for p in parts if p.strip()]


def split_page(text):
    sentences = split_sentences(text)
    if not sentences:
        return []

    model = get_model()
    vectors = model.encode(sentences, normalize_embeddings=True)

    chunks = []
    current = [sentences[0]]
    for i in range(1, len(sentences)):
        similarity = float(np.dot(vectors[i - 1], vectors[i]))
        if similarity < SIMILARITY_LIMIT or len(current) >= MAX_SENTENCES:
            chunks.append(" ".join(current))
            current = []
        current.append(sentences[i])
    chunks.append(" ".join(current))
    return chunks


def split_pages(pages):
    all_chunks = []
    for page in pages:
        for piece in split_page(page["text"]):
            all_chunks.append({"page": page["page"], "text": piece})
    return all_chunks


if __name__ == "__main__":
    from load import load_pdf, PDF_PATH
    from clean import clean_pages
    chunks = split_pages(clean_pages(load_pdf(PDF_PATH)))
    print("STEP 3 - CHUNK")
    print("Total chunks:", len(chunks))
    print("Chunk 1 (page", chunks[0]["page"], "):")
    print(chunks[0]["text"])