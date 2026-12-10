from load import load_pdf
from split import split_text
from embed import build_vector_store
from retrieval import retrieve, keyword_search

PDF_PATH = "data/The Bhagavad Gita.pdf"

def clean(text):
    return " ".join(text.split())

print("Loading the Bhagavad Gita (the first run takes a while)...")
chunks = split_text(load_pdf(PDF_PATH))
store = build_vector_store(chunks)

print("Tell me a problem from your life. Type exit to stop.")
while True:
    question = input("\nYour problem: ")
    if question.lower() == "exit":
        break

    passages = keyword_search(chunks, question, k=3)
    if not passages:
        passages = [r.page_content for r in retrieve(store, question, k=3)]

    print("\nRelated passages from the Gita:")
    for p in passages:
        print("-", clean(p))
        print()