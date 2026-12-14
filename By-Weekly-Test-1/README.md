# Corporate HR Policy Assistant (RAG)

A retrieval-augmented generation (RAG) system that answers employee policy questions using only the NovaPay Global HR Manual (`novapay_global_hr_manual_50p.pdf`). Every answer comes from the manual, cites its page, and returns `[not found]` when the manual does not contain the answer.

The project runs fully locally. Embeddings come from a sentence-transformers model on your machine, so no API key or paid account is needed.

## Architecture and Workflow

```
            INGESTION (runs once)
 PDF --> Extract text per page --> Remove repeated headers and notes
                                              |
                                              v
                             Split into overlapping chunks
                             (800 characters, 150 overlap)
                                              |
                                              v
                      Embed each chunk (all-MiniLM-L6-v2, local)
                                              |
                                              v
                      Store in ChromaDB (persisted to chroma_db/)

            QUERY (every question)
 Question --> Embed question --> Search ChromaDB (top 4 chunks)
                                              |
                                              v
                      Nearest chunk too far away? --> [not found]
                                              |
                                              v
                  Pick the sentence that best matches question keywords
                                              |
                                              v
                  Enough keyword coverage? --> [not found]
                                              |
                                              v
                  Return answer with page number and chunk ID
```

## Project Structure

```
By-Weekly-Test-1/
├── data/
│   └── novapay_global_hr_manual_50p.pdf
├── ingest.py          # PDF loading, cleaning, chunking, embedding, ChromaDB storage
├── rag.py             # Retrieval and answer generation, answer() function
├── main.py            # Runs the five assessment questions, saves results.json
├── requirements.txt
├── results.json       # Generated outputs for Q1 to Q5
├── chroma_db/         # Persisted vector database (created on first run)
└── README.md
```

## Setup

Requires Python 3.10 or later.

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

The first run downloads the embedding model (`all-MiniLM-L6-v2`, about 90 MB). Later runs use the local copy.

## Running the Project

```bash
python ingest.py    # Builds the ChromaDB index once
python main.py      # Answers Q1 to Q5 and writes results.json
```

`ingest.py` builds the index only if `chroma_db/` is empty. Later runs load the saved database, so the PDF is not re-embedded.

To force a rebuild after changing the ingestion code:

```bash
rm -rf chroma_db
python ingest.py
```

## Implementation Details

### PDF Ingestion
`load_pages()` in `ingest.py` reads each page with `pypdf` and keeps its page number. `clean_pages()` then removes text that does not carry policy content:

- Lines that repeat across four or more pages (headers, footers, and template paragraphs).
- Page headers and separators, such as `CHAPTER 2 | MODULE 11.0` and `=====`.
- Audit-style "Operational Compliance Note" lines.

### Text Chunking
`chunk_text()` splits each cleaned page into 800-character chunks with a 150-character overlap, so a sentence cut at a chunk boundary still appears whole in the next chunk. Each chunk keeps its page number, and its ID has the form `page11-chunk0`.

### Embedding Generation
`embed_texts()` uses `all-MiniLM-L6-v2` from sentence-transformers. It produces normalized 384-dimensional vectors, computed locally.

### ChromaDB Storage
`get_collection()` opens a `chromadb.PersistentClient` at `chroma_db/` with the collection `novapay_hr_manual`. The collection uses cosine distance (`hnsw:space: cosine`). Each record stores the chunk ID, text, embedding, and metadata (`page`, `chunk_index`).

### Retrieval and Answer Generation
`answer(question)` in `rag.py`:

1. Embeds the question with the same model.
2. Retrieves the 4 nearest chunks from ChromaDB.
3. Returns `[not found]` if the nearest chunk's cosine distance is above `0.6`.
4. Splits the retrieved chunks into sentences and scores each by how many question keywords it contains. Stopwords are removed, and simple plural stemming is applied.
5. Returns the highest-scoring sentence with its page and chunk ID, provided it covers at least half of the question's keywords. Otherwise it returns `[not found]`.

### Grounding and Not-Found Handling
The system never generates text from outside knowledge. Every answer is a sentence copied from the manual. If the closest chunk is unrelated, or the best sentence does not cover enough of the question, the answer is `[not found]`.

## Configuration

| Setting | File | Value | Purpose |
|---|---|---|---|
| `CHUNK_SIZE` | `ingest.py` | 800 | Characters per chunk |
| `CHUNK_OVERLAP` | `ingest.py` | 150 | Overlap between chunks |
| `BOILERPLATE_MIN_PAGES` | `ingest.py` | 4 | Lines repeated on this many pages are removed |
| `LOCAL_EMBED_MODEL` | `ingest.py` | `all-MiniLM-L6-v2` | Local embedding model |
| `TOP_K` | `rag.py` | 4 | Chunks retrieved per question |
| `MAX_DISTANCE` | `rag.py` | 0.6 | Cosine distance cutoff for "not found" |
| `MIN_KEYWORD_COVERAGE` | `rag.py` | 0.5 | Share of question keywords the answer must cover |

## Assessment Questions

| # | Question | Expected Answer | Source Page |
|---|---|---|---|
| Q1 | What is the cliff period and total vesting schedule for ESOPs granted to Band-3 engineers? | 1-year (12-month) cliff, at which 25% vests. Total schedule is 4 years (48 months), with the remaining 75% vesting in equal quarterly installments over 12 quarters. | 11 |
| Q2 | Which items are listed on the 4th-floor cafeteria lunch menu for this Friday? | `[not found]` | None |
| Q3 | What is the maximum daily hotel-lodging reimbursement limit, in USD, for employee business travel to Tier-1 international cities? | $350 USD per night, excluding local occupancy taxes. | 27 |
| Q4 | How many weeks of paid paternity leave are full-time employees entitled to, and within what period after the child's birth must the leave be taken? | 6 weeks (30 working days) of 100% paid leave, taken within 6 months (26 weeks) of the birth or adoption placement. | 39 |
| Q5 | What annual percentage rate (APR) is charged on NovaPay's consumer gold credit card? | `[not found]` | None |

Q2 and Q5 ask for information the manual does not contain, so the system should return `[not found]` for both.

## Generated Answers and Sources

Results from the most recent run of `python main.py`, saved in `results.json`:

| # | Generated Answer | Sources |
|---|---|---|
| Q1 | `SECTION 3.1: EMPLOYEE STOCK OWNERSHIP PLAN (ESOP) VESTING SCHEDULE Full-time Band-3 and above engineers receive equity grants under the NovaPay 2026 ESOP Plan.` | `Page 11 (page11-chunk0)` |
| Q2 | `[not found]` | None |
| Q3 | `For Tier-1 international cities (specifically London, New York, Tokyo, Zurich, and Singapore), the maximum daily hotel lodging reimbursement cap is $350 USD per night (excluding local occupancy taxes).` | `Page 27 (page27-chunk0` |
| Q4 | `SECTION 8.4: PARENTAL & PATERNITY LEAVE ENTITLEMENTS All full-time NovaPay employees globally are entitled to 6 weeks (30 working days) of 100% paid paternity leave following the birth or legal adoption of a child.` | `Page 39 (page39-chunk0)` |
| Q5 | `[not found]` | None |

## Expected vs. Actual

Compare the generated answers above with the expected answers in the assessment table. The generated answers are extracted sentences, so they may be shorter than the expected summaries but should contain the same key facts. If a generated answer omits a key figure, the expected answer is the reference.

## Limitations

- Answers are extracted sentences, not rewritten text. This keeps them grounded in the manual but can make them less polished.
- Keyword matching is simple. It may miss questions that use very different wording from the manual.
- Each answer comes from a single sentence on a single page, so a question that needs information from several places may get only part of the answer.