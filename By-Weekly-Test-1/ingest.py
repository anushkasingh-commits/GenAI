import os
import re
from collections import Counter

from dotenv import load_dotenv
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
import chromadb

load_dotenv(override=True)

PDF_PATH = os.path.join('data', 'novapay_global_hr_manual_50p.pdf')
CHROMA_PATH = 'chroma_db'
COLLECTION_NAME = 'novapay_hr_manual'
LOCAL_EMBED_MODEL = 'all-MiniLM-L6-v2'

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150

# A line that appears on at least this many pages is treated as boilerplate.
BOILERPLATE_MIN_PAGES = 4

# Lines containing these phrases are audit-style notes, not policy content.
SKIP_PHRASES = (
    'compliance note',
    'must verify',
    'deviation from the explicit parameters',
)

# Page header and separator lines, such as "CHAPTER 2 | MODULE 11.0: ..." and "=====".
HEADER_LINE = re.compile(r'^(chapter\s+\d+|document page|page \d+ of|=+$)', re.IGNORECASE)

_embedder = None


def get_embedder():
    global _embedder
    if _embedder is None:
        _embedder = SentenceTransformer(LOCAL_EMBED_MODEL)
    return _embedder


def normalize_line(line):
    return re.sub(r'\d+', '#', line.strip().lower())


def clean_pages(raw_pages):
    counts = Counter()
    for _, text in raw_pages:
        unique_lines = {normalize_line(l) for l in text.split('\n') if l.strip()}
        counts.update(unique_lines)

    cleaned = []
    for page_number, text in raw_pages:
        kept = []
        for line in text.split('\n'):
            s = line.strip()
            if not s:
                continue
            if HEADER_LINE.match(s):
                continue
            if counts[normalize_line(s)] >= BOILERPLATE_MIN_PAGES:
                continue
            if any(phrase in s.lower() for phrase in SKIP_PHRASES):
                continue
            kept.append(s)
        cleaned.append((page_number, ' '.join(kept)))
    return cleaned


def load_pages(pdf_path):
    reader = PdfReader(pdf_path)
    raw_pages = []
    for page_number, page in enumerate(reader.pages, start=1):
        raw_pages.append((page_number, (page.extract_text() or '').strip()))
    return clean_pages(raw_pages)


def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        if end >= len(text):
            break
        start = end - overlap
    return chunks


def embed_texts(texts):
    vectors = get_embedder().encode(texts, normalize_embeddings=True)
    return vectors.tolist()


def get_collection():
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={'hnsw:space': 'cosine'},
    )


def build_index(collection):
    pages = load_pages(PDF_PATH)

    ids = []
    documents = []
    metadatas = []

    for page_number, page_text in pages:
        if not page_text:
            continue
        for chunk_index, chunk in enumerate(chunk_text(page_text)):
            ids.append(f'page{page_number}-chunk{chunk_index}')
            documents.append(chunk)
            metadatas.append({'page': page_number, 'chunk_index': chunk_index})

    if not documents:
        raise ValueError('No text was extracted from the PDF.')

    embeddings = embed_texts(documents)

    collection.add(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
        embeddings=embeddings,
    )
    print(f'Indexed {len(documents)} chunks from {len(pages)} pages.')


def ensure_index():
    collection = get_collection()
    if collection.count() == 0:
        print('No saved index found. Building one now (runs locally)...')
        build_index(collection)
    return collection


if __name__ == '__main__':
    ensure_index()
    print('Index is ready.')