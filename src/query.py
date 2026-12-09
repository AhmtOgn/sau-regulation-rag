import sys

from langchain_chroma import Chroma
from langchain_ollama import ChatOllama, OllamaEmbeddings

from config import CHROMA_DIR, COLLECTION_NAME, EMBED_MODEL, LLM_MODEL

TOP_K = 4

# Qwen3 embedding modeli sorgu tarafında talimat ön eki ile daha iyi buluyor (#5).
QUERY_INSTRUCT = (
    "Instruct: Given a student's question, retrieve the regulation passage that answers it\n"
    "Query: "
)

NOT_FOUND = "Bu sorunun cevabını yönetmelikte bulamadım."

PROMPT = """Sen Sakarya Üniversitesi Ön Lisans ve Lisans Eğitim-Öğretim ve Sınav Yönetmeliği hakkında soruları cevaplayan bir asistansın.

Kurallar:
- Sadece aşağıdaki yönetmelik maddelerine dayanarak Türkçe cevap ver.
- Maddelerde olmayan hiçbir bilgiyi ekleme, tahmin yürütme.
- Maddeleri baştan sona dikkatle oku; cevap bir maddenin ortasındaki bir fıkrada olabilir.
- Soruyla ilgili bilgi maddelerde kısmen bile varsa o bilgiyi aktar. Madde başka bir yönergeye yönlendiriyorsa bunu belirt.
- Sadece maddelerin hiçbiri soruyla ilgili değilse yalnızca şunu yaz: "{not_found}"
- Cevabında dayandığın madde numarasını belirt (örnek: MADDE 21).

Yönetmelik maddeleri:
{context}

Soru: {question}
Cevap:"""

store = Chroma(
    collection_name=COLLECTION_NAME,
    embedding_function=OllamaEmbeddings(model=EMBED_MODEL),
    persist_directory=CHROMA_DIR,
)
llm = ChatOllama(model=LLM_MODEL, temperature=0)


def retrieve(question, k=TOP_K):
    """Soruya en yakın k chunk'ı getirir."""
    return store.similarity_search(QUERY_INSTRUCT + question, k=k)


def build_prompt(question, docs):
    """Getirilen chunk'lardan LLM'e gidecek prompt'u kurar."""
    context = "\n\n---\n\n".join(d.page_content for d in docs)
    return PROMPT.format(not_found=NOT_FOUND, context=context, question=question)


def answer(question):
    """Soruyu cevaplar: (cevap, kaynak chunk'lar) döndürür."""
    docs = retrieve(question)
    if not docs:  # koleksiyon boş (ingest çalıştırılmamış) -> modele uydurma fırsatı verme
        return NOT_FOUND, docs
    return llm.invoke(build_prompt(question, docs)).content, docs


def answer_stream(question):
    """answer() ile aynı, ama cevabı parça parça üretir: (generator, kaynak chunk'lar)."""
    docs = retrieve(question)
    if not docs:
        return iter([NOT_FOUND]), docs
    stream = llm.stream(build_prompt(question, docs))
    return (chunk.content for chunk in stream), docs


def sources(docs):
    """Getirilen chunk'ların maddelerini tekrarsız, sırasıyla döndürür: ['MADDE 21 - Mazeret sınavı', ...]"""
    seen = dict.fromkeys(f"MADDE {d.metadata['madde']} - {d.metadata['baslik']}" for d in docs)
    return list(seen)


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or input("Soru: ")
    text, docs = answer(question)
    print(text)
    print("\nKaynaklar:")
    for s in sources(docs):
        print(f"- {s}")
