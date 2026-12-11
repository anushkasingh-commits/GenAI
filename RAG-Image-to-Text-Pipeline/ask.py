# ask.py
# Purpose: Step 7 - Generate the answer with an LLM.
# The LLM only sees the retrieved chunks, cites the page, and says "Not found"
# when the answer is not in the document.
# Running this file starts the chat (the demo). Type exit to stop.

from langchain_huggingface import HuggingFacePipeline
from load import load_pdf, PDF_PATH
from clean import clean_pages
from split import split_pages
from embed import build_vector_store
from retrieval import hybrid_search

llm = HuggingFacePipeline.from_model_id(
    model_id="Qwen/Qwen2.5-0.5B-Instruct",
    task="text-generation",
    pipeline_kwargs={"max_new_tokens": 150, "return_full_text": False},
)


def build_context(chunks):
    lines = []
    for chunk in chunks:
        lines.append(f"[Page {chunk['page']}] {chunk['text']}")
    return "\n".join(lines)


def ask(question, chunks):
    context = build_context(chunks)
    prompt = (
        "<|im_start|>system\n"
        "Answer the question in 1 or 2 short sentences using ONLY the context. "
        "End the answer with the page it came from, like (Page 2). "
        "If the answer is not in the context, reply exactly: Not found in the document."
        "<|im_end|>\n"
        f"<|im_start|>user\nContext:\n{context}\n\nQuestion: {question}<|im_end|>\n"
        "<|im_start|>assistant\n"
    )
    return llm.invoke(prompt).strip()

import sys, datetime
print("STEP 0 - RUN INFO")
print("Python:", sys.version.split()[0])
print("PDF:", PDF_PATH)
print("Time:", datetime.datetime.now())

if __name__ == "__main__":
    pages = load_pdf(PDF_PATH)
    print("STEP 1 - LOAD & EXTRACT (OCR)")
    print("Pages loaded:", len(pages))

    pages = clean_pages(pages)
    print("STEP 2 - CLEAN")
    print("Pages after cleaning:", len(pages))

    chunks = split_pages(pages)
    print("STEP 3 - CHUNK")
    print("Total chunks:", len(chunks))

    collection = build_vector_store(chunks)

    print("\nChat with your PDF. Type exit to stop.")
    while True:
        question = input("Question: ")
        if question.lower() == "exit":
            break
        top = hybrid_search(collection, chunks, question)
        print("STEP 6 - RETRIEVE (top 3 pages):", [c["page"] for c in top])
        print("STEP 7 - ANSWER:", ask(question, top))
        print()