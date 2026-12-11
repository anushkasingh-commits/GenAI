# embed.py
# Purpose: Steps 4 and 5 - Embed and Vector Store.
# Step 4: turn each chunk into a vector with all-MiniLM-L6-v2 (Sentence Transformers).
# Step 5: store the vectors in ChromaDB, with the page number as metadata.

import chromadb
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
_model = None


def get_model():
    # Load the model only once
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def build_vector_store(chunks):
    model = get_model()
    texts = [chunk["text"] for chunk in chunks]
    vectors = model.encode(texts, normalize_embeddings=True).tolist()

    client = chromadb.Client()
    collection = client.get_or_create_collection(name="pdf_chunks")
    collection.add(
        ids=[str(i) for i in range(len(chunks))],
        documents=texts,
        embeddings=vectors,
        metadatas=[{"page": chunk["page"]} for chunk in chunks],
    )
    print("STEP 4 & 5 - EMBED AND VECTOR STORE")
    print("Chunks stored in ChromaDB:", collection.count())
    return collection