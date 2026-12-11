# rag_eval.py
# Purpose: Step 8 - Evaluation.
# Runs the naive baseline (plain top-3 dense search) and your required pipeline
# (hybrid search + answer) on golden_test_set.csv, then saves results.csv.
#
# Metrics (simple versions):
# - Hit Rate @3: the correct page is in the top 3 chunks
# - MRR: 1 / position of the first correct-page chunk in the top 3 (0 if none)
# - Answer Correctness: share of the expected keywords that appear in the answer
# - Faithfulness: share of the answer's words that appear in the retrieved context
# - Refusal Rate: share of "should refuse" questions where the bot said Not found

import re
import pandas as pd
from load import load_pdf, PDF_PATH
from clean import clean_pages
from split import split_pages
from embed import build_vector_store
from retrieval import naive_search, hybrid_search
from ask import ask

TOP_K = 3


def keyword_score(answer, keywords):
    found = [k for k in keywords if k.lower() in answer.lower()]
    return len(found) / len(keywords)


def faithfulness_score(answer, context):
    words = [w for w in re.findall(r"\w+", answer.lower()) if len(w) > 3]
    if not words:
        return 0
    context_words = set(re.findall(r"\w+", context.lower()))
    supported = [w for w in words if w in context_words]
    return len(supported) / len(words)


def average(values):
    if not values:
        return 0
    return round(sum(values) / len(values), 2)


def run_pipeline(name, search_fn, collection, chunks, golden):
    hits, rrs, correct, faithful, refusals = [], [], [], [], []

    print(f"\n--- Running: {name} ---")
    for row in golden:
        question = row["question"]
        top = search_fn(collection, chunks, question)[:TOP_K]
        answer = ask(question, top)
        context = " ".join(c["text"] for c in top)
        refused = "not found" in answer.lower()

        if row["should_refuse"] == "yes":
            refusals.append(1 if refused else 0)
        else:
            pages = [c["page"] for c in top]
            rank = None
            for position, page in enumerate(pages, start=1):
                if page == row["relevant_page"]:
                    rank = position
                    break
            keywords = [k.strip() for k in row["keywords"].split("|")]

            hits.append(1 if rank else 0)
            rrs.append(1 / rank if rank else 0)
            correct.append(keyword_score(answer, keywords))
            faithful.append(faithfulness_score(answer, context))

        print("Question:", question)
        print("Answer:  ", answer)

    return {
        "Hit Rate @3": average(hits),
        "MRR": average(rrs),
        "Answer Correctness": average(correct),
        "Faithfulness": average(faithful),
        "Refusal Rate": average(refusals),
    }


if __name__ == "__main__":
    pages = clean_pages(load_pdf(PDF_PATH))
    chunks = split_pages(pages)
    collection = build_vector_store(chunks)
    golden = pd.read_csv("golden_test_set.csv").to_dict("records")

    print("\nSTEP 8 - EVALUATION")
    print("Questions in golden set:", len(golden))

    naive = run_pipeline("A. Naive RAG baseline", naive_search, collection, chunks, golden)
    required = run_pipeline("B. Required pipeline", hybrid_search, collection, chunks, golden)

    table = pd.DataFrame({
        "metric": list(naive.keys()),
        "naive_baseline": list(naive.values()),
        "required_pipeline": list(required.values()),
    })
    table.to_csv("results.csv", index=False)

    print("\nRESULTS (saved to results.csv)")
    print(table.to_string(index=False))

    print("RUN COMPLETE")