# RAG Assistant over Image-Based PDFs

A Retrieval Augmented Generation (RAG) assistant that answers questions from a PDF whose text is inside images. The assistant reads the PDF with OCR, cleans and chunks the text, stores the chunks as embeddings, retrieves the best chunks with hybrid search, and answers using only those chunks, citing the page number. If the answer is not in the document, it replies "Not found in the document."

## Pipeline

| Step | File | What it does |
|---|---|---|
| 1. Load & Extract | `load.py` | Converts each PDF page to an image and runs OCR (pytesseract) to get the text. Keeps the page number. |
| 2. Clean | `clean.py` | Normalizes text, joins words split at line ends, removes page numbers, repeated headers/footers and duplicate lines, and collapses whitespace. |
| 3. Chunk | `split.py` | Semantic chunking: splits pages into sentences and starts a new chunk when meaning changes. Each chunk keeps its page number. |
| 4. Embed | `embed.py` | Creates vectors with the Sentence Transformers model `all-MiniLM-L6-v2`. |
| 5. Vector Store | `embed.py` | Stores the vectors and page metadata in ChromaDB. |
| 6. Retrieve | `retrieval.py` | Hybrid search: BM25 keyword search and dense search, merged with Reciprocal Rank Fusion. Returns the top 3 chunks. |
| 7. Generate | `ask.py` | Sends the top chunks to a local LLM (Qwen2.5-0.5B-Instruct), which answers only from the context, cites the page, and refuses when the answer is missing. |
| 8. Evaluate | `rag_eval.py` | Runs a naive baseline (plain top-3 dense search) and the required pipeline on `golden_test_set.csv`, then saves `results.csv`. |

## Project Structure

```
RAG-Image-to-Text-Pipeline/
├── samplePDF/
│   └── RAG_Pipeline_Guide.pdf   # image-based input PDF
├── load.py
├── clean.py
├── split.py
├── embed.py
├── retrieval.py
├── ask.py
├── rag_eval.py
├── golden_test_set.csv          # evaluation questions
├── requirement.txt
├── results.csv                  # created by rag_eval.py
├── terminal_output.txt          # created by running ask.py
└── README.md
```

## Setup

### 1. Install system tools (macOS)

```bash
brew install poppler tesseract
```

### 2. Create a virtual environment and install Python packages

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirement.txt
```

Run `source .venv/bin/activate` each time you open a new terminal.

## How to Run

Run these commands from the project folder with the virtual environment active.

```bash
# Step 1: OCR
python load.py

# Step 2: Clean
python clean.py

# Step 3: Chunk
python split.py

# Steps 1-7 with a chat: type your questions, then "exit"
python ask.py

# Step 8: Evaluation (creates results.csv)
python rag_eval.py
```

To save the terminal output for submission:

```bash
python ask.py > terminal_output.txt
```

## Demo Questions

1. What does RAG stand for?
2. Why do we need OCR on this PDF?
3. What does hybrid search combine?
4. Plus one question from the instructor.

## Evaluation

`rag_eval.py` compares two pipelines on `golden_test_set.csv`:

- **A. Naive RAG baseline:** plain top-3 dense search.
- **B. Required pipeline:** hybrid search (BM25 + dense, merged with Reciprocal Rank Fusion) with top K = 3.

Metrics:

- **Hit Rate @3:** the correct page is in the top 3 chunks.
- **MRR:** mean reciprocal rank of the first correct-page chunk.
- **Answer Correctness:** share of expected keywords found in the answer.
- **Faithfulness:** share of the answer's words found in the retrieved context.
- **Refusal Rate:** share of out-of-document questions where the bot replied "Not found".

Results are saved to `results.csv`.

## Notes

- Answer correctness and faithfulness are simple keyword-based measures, so treat them as approximate.
- The Qwen2.5-0.5B model is small and its answers may be weak. A larger model can be used by changing the `llm` setup in `ask.py`.
- The first run downloads the Qwen and MiniLM models, so it needs internet access.
- Do not commit `.env` or `.venv/`. Add them to `.gitignore`.