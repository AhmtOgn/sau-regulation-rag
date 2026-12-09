# 🎓 SAÜ Regulation RAG

A local **Retrieval-Augmented Generation (RAG)** system that answers questions about the
**Sakarya University Associate and Undergraduate Education and Examination Regulation**
(*SAÜ Ön Lisans ve Lisans Eğitim-Öğretim ve Sınav Yönetmeliği*).

Ask a question in Turkish, and the system finds the relevant articles of the regulation and
answers using only those articles, showing which articles it used.
Everything runs on your own machine: no data leaves the computer.

> SWE307 Big Data – Project 4: *RAG-AI Platform with vector DB*

## Features

- 📄 **PDF → Markdown** conversion of the regulation with Docling
- ✂️ **Article-based chunking**: one regulation article (MADDE) per chunk, long articles split further
- 🔎 **Semantic search** with qwen3-embedding and ChromaDB
- 🤖 **Grounded answers** from Llama 3.2: answers only from the retrieved articles, says *"bulamadım"* otherwise
- 📚 **Source panel**: every answer shows the cited articles with their full text
- 💬 **Chat interface** with streaming answers and example questions (Streamlit)

## Architecture

The system has two pipelines. **Ingestion** runs once and fills the vector database;
**query** runs for every question.

```mermaid
flowchart LR
    subgraph Ingestion["1 · Ingestion (run once)"]
        A[PDF] -->|Docling| B[Markdown]
        B -->|regex + LangChain| C[79 chunks]
        C -->|qwen3-embedding:4b| D[(ChromaDB)]
    end
    subgraph Query["2 · Query (every question)"]
        Q[Question] -->|qwen3-embedding:4b| E[Query vector]
        E -->|similarity search, k=4| D
        D --> F[Top-4 chunks]
        F --> G[Prompt: rules + chunks + question]
        G -->|Llama 3.2 via Ollama| H[Answer + sources]
    end
```

### How each step works

| Step | File | What happens | Why |
|------|------|--------------|-----|
| Conversion | `src/convert.py` | Docling reads the PDF layout and exports Markdown | Clean text with headings; PDFs are hard to split directly |
| Chunking | `src/chunk.py` | Split on `MADDE N -` (regex), then `RecursiveCharacterTextSplitter(1200, 150)` for long articles. Each chunk starts with `MADDE N - <title>` | An article is the natural unit of meaning; the header keeps context in every piece |
| Embedding + storage | `src/ingest.py` | Each chunk → 2560-dim vector (qwen3-embedding:4b) → ChromaDB with metadata `{madde, baslik, parca}` | Metadata lets us show sources; fixed ids make re-ingest idempotent |
| Retrieval | `src/query.py` | Question (with the Qwen3 query instruction) → vector → 4 nearest chunks | The instruction prefix improves search quality for Qwen3 embeddings |
| Generation | `src/query.py` | Prompt with rules + 4 chunks + question → Llama 3.2, temperature 0 | Rules keep the model grounded; temperature 0 makes answers repeatable |
| Interface | `src/app.py` | Streamlit chat; shows answer, cited articles, and system info | Users can check the answer against the source text |

## Tech Stack

| Component        | Tool                         |
|------------------|------------------------------|
| PDF conversion   | Docling (IBM)                |
| Chunking         | LangChain text splitters     |
| Embedding model  | qwen3-embedding:4b           |
| Vector database  | ChromaDB                     |
| LLM server       | Ollama                       |
| LLM              | Llama 3.2 (3B)               |
| Interface        | Streamlit                    |
| Language         | Python 3.14                  |

## Setup

### 1. Ollama and models
Install [Ollama](https://ollama.com), then pull the models:
```bash
ollama pull llama3.2
ollama pull qwen3-embedding:4b
```

### 2. Python environment
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
```
The CPU build of PyTorch is installed first because Docling needs it and the default build is several GB larger.

## Usage

Run all commands from the repository root (the `chroma_db/` path is relative to it).

```bash
python src/convert.py    # PDF → Markdown (optional, the .md file is already in the repo)
python src/ingest.py     # Chunk + embed + store in ChromaDB (run again after chunking changes)
python src/query.py "Mazeret sınavına nasıl başvurulur?"   # Ask from the terminal
streamlit run src/app.py # Chat interface at http://localhost:8501
```

Models and paths are set in `src/config.py`. If you change `EMBED_MODEL`, run `ingest.py` again,
because query and document vectors must come from the same model.

## Project Structure

```
.
├── data/
│   ├── sau_yonetmelik.pdf     # Input: the regulation
│   └── sau_yonetmelik.md      # Docling output (committed so teammates skip conversion)
├── src/
│   ├── config.py              # Model names, ChromaDB path, collection name
│   ├── convert.py             # PDF → Markdown (Docling)
│   ├── chunk.py               # Article-based chunking (+ title fix for MADDE 17)
│   ├── ingest.py              # Embeddings → ChromaDB
│   ├── query.py               # Retrieval + prompt + Llama 3.2
│   └── app.py                 # Streamlit chat interface
├── chroma_db/                 # Vector database (generated, git-ignored)
├── requirements.txt
└── CONTRIBUTING.md            # Branch, commit and PR conventions
```

## Evaluation

10 questions were tested (8 answerable, 2 not in the regulation) with
qwen3-embedding:4b, Llama 3.2 3B, k=4, temperature=0.

| # | Question | Expected | Retrieval | Answer |
|---|----------|----------|-----------|--------|
| 1 | Bir dönemde kaç ders alabilirim? | MADDE 7 | ✅ | ✅ 25 or 30+10 ECTS depending on GPA |
| 2 | Ders kaydı nasıl yapılır? | MADDE 7 | ✅ | ✅ |
| 3 | Mazeret sınavına nasıl başvurabilirim? | MADDE 21 | ✅ | ✅ |
| 4 | Sınav sonuçları en geç ne zaman açıklanmalı? | MADDE 18 | ✅ | ✅ Within one week |
| 5 | Devamsızlık yüzünden sınava girebilir miyim? | MADDE 17 | ✅ | 🟡 Correct clause, but 70% / 80% rule missing |
| 6 | Kaydımı dondurabilir miyim? | MADDE 40 | ✅ | ✅ |
| 7 | Mezuniyet için ne gerekiyor? | MADDE 35 | ✅ | 🟡 Only the ECTS clause, GPA ≥ 2.00 missing |
| 8 | Staj yapmanın zamanı ne zaman? | MADDE 16 (6) | ✅ | ❌ Wrong clause (5) used |
| 9 | Yemekhane kaçta açılıyor? | none | – | ✅ "Not found" |
| 10 | Kampüste cami var mı? | none | – | ✅ "Not found" |

**Result:** retrieval 10/10; answers 7 correct, 2 partial, 1 wrong.

### Findings
- **All errors are in generation, not retrieval.** The correct article was always
  retrieved; the 3B model sometimes picks the wrong clause or stops early.
- **Data quality matters.** Docling merged a chapter heading into the title of MADDE 17
  ("İtiraz, Ders Tanım ve Uygulamaları Derslerin yapılma ilkeleri"). The title is part of
  every chunk, so "İtiraz" pulled the article towards the wrong topic. After fixing it in
  `chunk.py` (`TITLE_FIXES`), question 5 went from "not found" to the correct clause.
- **Wording matters.** *"Derslere devam zorunluluğu nedir?"*, the same question in the
  regulation's own words, returns the full answer (70% theory / 80% practice, MADDE 17).
- **Yes/no questions are unreliable.** In one run the model answered question 5 with
  "girebilirsiniz", the opposite of the article ("...giremezler"). Fact questions work
  better than inference questions with negation. The source panel lets the user check.
- **Over-refusal fix:** the first prompt ("if the answer is not in the articles, only write
  'not found'") made the model refuse even when the right article was retrieved. The rule
  now applies only if none of the articles is relevant; questions 9 and 10 still return
  "not found", so no hallucination was introduced.
- **Embedding model:** with qwen3-embedding:0.6b, MADDE 17 was not retrieved at all for
  question 5. Switching to 4b and adding the Qwen3 query instruction fixed retrieval.
- **Tried and dropped:** a few-shot prompt for shorter answers (accuracy dropped) and
  query rewriting (Llama 3.2 3B echoed the question unchanged).
- **Small changes in the question change the answer.** Retrieved chunks depend on the exact
  wording, and the 3B model's answer depends on the chunks, even at temperature 0.

## Limitations and Future Work

- **Small model:** Llama 3.2 (3B) sometimes picks the wrong clause, stops early, or
  misreads negation in yes/no questions. A larger model (e.g. 8B) would help, but the
  assignment requires Llama 3.2.
- **Answers copy the article text** instead of summarizing. We kept this on purpose:
  attempts to shorten the answers reduced accuracy.
- **Wording sensitivity:** questions phrased like the regulation work best.
  Possible next steps: hybrid search (BM25 + vectors), a reranker, or query rewriting
  with a larger model.
- **Single document:** only this regulation is indexed; other directives it refers to
  (e.g. *Kayıt Dondurma Yönergesi*) are not.

## Team

- Ahmet Oğan (@AhmtOgn)
- Enes Çelik (@Kiroji1)
- Obada Smaisem (@USM279)
