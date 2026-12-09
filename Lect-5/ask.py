import os
from dotenv import load_dotenv
from langchain_huggingface import HuggingFacePipeline
from load import load_pdf
from split import split_text
from embed import build_vector_store
from retrieval import retrieve

load_dotenv()

llm = HuggingFacePipeline.from_model_id(
    model_id="Qwen/Qwen2.5-0.5B-Instruct",
    task="text-generation",
    pipeline_kwargs={"max_new_tokens": 200, "return_full_text": False},
)


def ask(question, context):
  prompt = (
      "<|im_start|>system\n"
      "Answer the question in 1 short sentence using ONLY the provided"
      " context. "
      "If the answer is not in the context, say 'Not"
      " found'.<|im_end|>\n"
      f"<|im_start|>user\nContext:\n{context}\n\nQuestion:"
      f" {question}<|im_end|>\n"
      "<|im_start|>assistant\n"
  )
  return llm.invoke(prompt).strip()


if __name__ == "__main__":
  text = load_pdf(
      "/Users/anushkasingh/GenAI/Lect-5/samplePDF/Internship_Policy.pdf"
  )
  texts = split_text(text)
  store = build_vector_store(texts)
  print("Chat with your PDF: Type exit.")

  while True:
    question = input("Question: ")
    if question.lower() == "exit":
      break
    print(ask(question, retrieve(store, question)))