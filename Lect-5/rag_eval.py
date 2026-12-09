import time
from load import load_pdf
from split import split_text
from embed import build_vector_store
from retrieval import retrieve
from ask import ask

pdf_path = "/Users/anushkasingh/GenAI/Lect-5/samplePDF/Internship_Policy.pdf"
golden_set = [
    (
        "Minimum and maximum internship duration?", "Six weeks to 12 months.", "six weeks, 12 months",
    ),
    (
        "Minimum marks or GPA needed?", "At least 60% marks (or 6.0/10 GPA).", "60%, 6.0/10",
    ),
    (
        "Who owns the project IP and source code?", "UIDAI retains all rights.", "UIDAI, intellectual property, source code",
    ),
]

store = build_vector_store(split_text(load_pdf(pdf_path)))

hits, rrs, grounded, correctness, times = [], [], [], [], []
for question, ref_ans, ref_chunk in golden_set:
  start = time.time()
  context = retrieve(store, question)
  answer = ask(question, context)
  times.append(time.time() - start)

  keywords = [k.strip() for k in ref_chunk.split(",")]
  # Since `context` is a single string, check keyword presence in `context`
  matched_kw = [k for k in keywords if k.lower() in context.lower()]
  rank = 1 if matched_kw else None

  hits.append(1 if rank else 0)
  rrs.append(1 / rank if rank else 0)
  grounded.append(1 if all(k.lower() in context.lower() for k in keywords) else 0)
  correctness.append(1 if ref_ans.lower() in answer.lower() else 0)

  print(f"Question: {question}")
  print(f"Answer: {answer}")
  print(f"Context: {context}")
  print(f"Rank: {rank}")
  print(f"Hits: {hits}")
  print(f"RRs: {rrs}")
  print(f"Grounded: {grounded}")
  print(f"Correctness: {correctness}\n")