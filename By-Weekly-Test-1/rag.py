import re

from ingest import embed_texts, ensure_index

TOP_K = 4

# Cosine distance: lower means more similar. Chunks farther than this are unrelated.
MAX_DISTANCE = 0.6

# The best sentence must cover at least this share of the question's keywords.
MIN_KEYWORD_COVERAGE = 0.5

NOT_FOUND = '[not found]'

STOPWORDS = {
    'what', 'which', 'who', 'how', 'many', 'much', 'when', 'where', 'why',
    'the', 'and', 'for', 'are', 'is', 'was', 'were', 'be', 'to', 'of', 'in',
    'on', 'a', 'an', 'by', 'at', 'or', 'as', 'with', 'that', 'this', 'from',
    'within', 'after', 'must', 'does', 'do', 'has', 'have', 'any',
    'there', 'their', 'its', 'it', 'than', 'between', 'about', 'each',
}

collection = None


def get_collection():
    global collection
    if collection is None:
        collection = ensure_index()
    return collection


def normalize_word(word):
    # Very simple stemming so "ESOPs" matches "ESOP" and "grants" matches "grant".
    if len(word) > 3 and word.endswith('s'):
        return word[:-1]
    return word


def keywords(text):
    words = re.findall(r'[a-z0-9]+', text.lower())
    return {
        normalize_word(w)
        for w in words
        if w not in STOPWORDS and len(w) > 2
    }


def split_sentences(text):
    # Splits on sentence endings. Good enough for this manual's plain text.
    text = re.sub(r'\s+', ' ', text).strip()
    parts = re.split(r'(?<=[.!?])\s+', text)
    return [p.strip() for p in parts if len(p.strip()) > 20]


def answer(question: str) -> dict:
    question = (question or '').strip()
    if not question:
        return {'answer': NOT_FOUND, 'sources': []}

    collection = get_collection()

    query_embedding = embed_texts([question])[0]
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=TOP_K,
    )

    documents = results['documents'][0]
    metadatas = results['metadatas'][0]
    distances = results['distances'][0]
    chunk_ids = results['ids'][0]

    # Nothing close enough in the PDF.
    if not documents or distances[0] > MAX_DISTANCE:
        return {'answer': NOT_FOUND, 'sources': []}

    question_words = keywords(question)
    if not question_words:
        return {'answer': NOT_FOUND, 'sources': []}

    # Score every sentence in the retrieved chunks by how many question keywords it contains.
    scored = []
    for chunk_id, doc, meta in zip(chunk_ids, documents, metadatas):
        for sentence in split_sentences(doc):
            overlap = len(question_words & keywords(sentence))
            if overlap > 0:
                scored.append((overlap, sentence, chunk_id, meta['page']))

    if not scored:
        return {'answer': NOT_FOUND, 'sources': []}

    # Keep only the best sentence, so the answer is short and comes from one page.
    scored.sort(key=lambda s: -s[0])
    best_overlap, best_sentence, best_id, best_page = scored[0]

    coverage = best_overlap / len(question_words)
    if coverage < MIN_KEYWORD_COVERAGE:
        return {'answer': NOT_FOUND, 'sources': []}

    return {
        'answer': best_sentence,
        'sources': [f'Page {best_page} ({best_id})'],
    }