# SAÜ Regulation RAG

A local Retrieval-Augmented Generation (RAG) system that answers questions about the
**Sakarya University Associate and Undergraduate Education and Examination Regulation**.
Everything runs on your own machine: no data leaves the computer.

SWE307 Big Data – Project 4

## Architecture

The system has two pipelines:

**1. Ingestion (run once)**
```
PDF → Docling → Markdown → Chunking → qwen3-embedding → ChromaDB
```

**2. Query (run for each question)**
```
Question → qwen3-embedding → ChromaDB (similarity search) → Prompt + retrieved chunks → Llama 3.2 → Answer
```

## Tech Stack

| Component        | Tool                         |
|------------------|------------------------------|
| PDF conversion   | Docling (IBM)                |
| Chunking         | LangChain text splitters     |
| Embedding model  | qwen3-embedding:4b           |
| Vector database  | ChromaDB                     |
| LLM server       | Ollama                       |
| LLM              | Llama 3.2                    |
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

## Usage

```bash
python src/convert.py   # PDF → Markdown (opsiyonel, .md repoda hazır)
python src/ingest.py    # Chunk + embed + ChromaDB
python src/query.py "Mazeret sınavına nasıl başvurulur?"   # Soru sor
streamlit run src/app.py   # Sohbet arayüzü (http://localhost:8501)
```

Komutları repo kök dizininden çalıştırın (`chroma_db/` yolu köke göredir).

## Project Structure

```
data/   Input PDF and generated Markdown
src/    Pipeline source code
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
| 5 | Devamsızlık yüzünden sınava girebilir miyim? | MADDE 17 | ✅ (rank 2) | ❌ "Not found" |
| 6 | Kaydımı dondurabilir miyim? | MADDE 40 | ✅ | ✅ |
| 7 | Mezuniyet için ne gerekiyor? | MADDE 35 | ✅ | ✅ All courses + GPA ≥ 2.00 (ECTS clause missing) |
| 8 | Staj yapmanın zamanı ne zaman? | MADDE 16 (6) | ✅ | ❌ Wrong clause (5) used |
| 9 | Yemekhane kaçta açılıyor? | none | – | ✅ "Not found" |
| 10 | Kampüste cami var mı? | none | – | ✅ "Not found" |

**Result:** retrieval 10/10, answers 8/10.

### Findings
- **All errors are in generation, not retrieval.** The correct article was always
  retrieved; the 3B model sometimes fails to use it.
- **Wording matters.** Question 5 fails, but the same question in the regulation's
  own words, *"Derslere devam zorunluluğu nedir?"*, returns the correct answer
  (70% theory / 80% practice, MADDE 17). "Devamsızlık yüzünden" pulls in excuse-related
  articles (MADDE 21, 8) that mislead the model.
- **Embedding model:** with qwen3-embedding:0.6b, MADDE 17 was not retrieved at all
  for question 5. Switching to 4b and adding the Qwen3 query instruction fixed retrieval.
- **Over-refusal fix:** the first prompt ("if the answer is not in the articles, only
  write 'not found'") made the model refuse even when the right article was retrieved.
  Softening the rule to "only if none of the articles is relevant" fixed questions 6
  and 7 without causing hallucinations on questions 9 and 10.
- **Answer style:** the model tends to copy article text. A few-shot prompt for shorter
  answers was tried but reduced accuracy, so the grounded version was kept.

## Team

- Ahmet Oğan (@AhmtOgn)
- Enes Çelik (@Kiroji1)
- Obada Smaisem (@USM279)