# retrieval.py
# Purpose: Step 6 - Retrieve with Hybrid Search.
# Two searches run: BM25 (keywords) and dense search (meaning).
# Their rankings are merged with Reciprocal Rank Fusion (RRF).
# naive_search is the plain dense search used as the baseline in step 8.

import re
from rank_bm25 import BM25Okapi
from embed import get_model


def tokenize(text):
    return re.findall(r"\w+", text.lower())


def dense_ranking(collection, chunks, question):
    query_vector = get_model().encode([question], normalize_embeddings=True).tolist()
    results = collection.query(query_embeddings=query_vector, n_results=len(chunks))
    return [int(i) for i in results["ids"][0]]


def bm25_ranking(chunks, question):
    bm25 = BM25Okapi([tokenize(chunk["text"]) for chunk in chunks])
    scores = bm25.get_scores(tokenize(question))
    return sorted(range(len(chunks)), key=lambda i: scores[i], reverse=True)


def rrf_merge(rankings, k=60):
    scores = {}
    for ranking in rankings:
        for position, chunk_index in enumerate(ranking, start=1):
            scores[chunk_index] = scores.get(chunk_index, 0) + 1 / (k + position)
    return sorted(scores, key=lambda i: scores[i], reverse=True)


def hybrid_search(collection, chunks, question, top_k=3):
    dense = dense_ranking(collection, chunks, question)
    keyword = bm25_ranking(chunks, question)
    merged = rrf_merge([dense, keyword])
    return [chunks[i] for i in merged[:top_k]]


def naive_search(collection, chunks, question, top_k=3):
    dense = dense_ranking(collection, chunks, question)
    return [chunks[i] for i in dense[:top_k]]