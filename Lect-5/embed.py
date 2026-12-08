from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_huggingface import HuggingFaceEmbeddings
from load import load_pdf
from split import split_text

load_dotenv()

def build_vector_store(chunks, batch_size=60):
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    vector_store = InMemoryVectorStore.from_texts(
        texts=[chunk.page_content for chunk in chunks],
        embedding=embeddings,
    )
    return vector_store

if __name__ == "__main__":
    chunks = split_text(load_pdf("/Users/anushkasingh/GenAI/Lect-5/samplePDF/Internship_Policy.pdf"))
    store = build_vector_store(chunks)
    print(store)