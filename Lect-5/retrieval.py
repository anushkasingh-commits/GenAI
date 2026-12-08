from load import load_pdf
from split import split_text
from embed import build_vector_store

def retrieve(store, question, k=3):
    results = store.similarity_search(question, k=k)
    context = ""
    for r in results:
        context += r.page_content
    return context

if __name__ == "__main__":
    chunks = split_text(load_pdf("/Users/anushkasingh/GenAI/Lect-5/samplePDF/Internship_Policy.pdf"))
    store = build_vector_store(chunks)
    answer_context = ask(store, "What is the internship policy?")
    print(answer_context)
