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

## Team

- Ahmet Oğan (@AhmtOgn)
- Enes Çelik (@Kiroji1)
- Obada Smaisem (@USM279)