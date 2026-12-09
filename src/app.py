import re
import streamlit as st

from config import EMBED_MODEL, LLM_MODEL
from query import NOT_FOUND, TOP_K, answer_stream, store

st.set_page_config(page_title="SAÜ Yönetmelik Asistanı", page_icon="🎓")
st.title("🎓 SAÜ Yönetmelik Asistanı")
st.caption("Ön Lisans ve Lisans Eğitim-Öğretim ve Sınav Yönetmeliği hakkında soru sorun.")

def merge_parts(parts):
    """Ardışık parçaları birleştirir; chunk_overlap yüzünden tekrar eden kısmı atar."""
    merged = []
    prev_no, prev_body = None, ""
    for no, body in parts:
        if merged and no == prev_no + 1:
            k = max((k for k in range(len(body), 0, -1) if prev_body.endswith(body[:k])), default=0)
            merged[-1] += body[k:] if k >= 20 else "\n\n" + body  # kısa eşleşme tesadüf olabilir
        else:
            merged.append(body)
        prev_no, prev_body = no, body
    return "\n\n[...]\n\n".join(merged)


def cited(text, srcs):
    """Cevapta adı geçen maddeleri döndürür; hiçbiri geçmiyorsa en alakalı olanı."""
    nums = {int(n) for n in re.findall(r"MADDE\s*(\d+)", text)}
    picked = [s for s in srcs if s["madde"] in nums]
    return picked or srcs[:1]

def to_sources(docs):
    """Chunk'ları maddeye göre gruplar: [{madde, baslik, metin}, ...] (getirilme sırasıyla)."""
    grouped = {}
    for d in docs:
        m = d.metadata["madde"]
        if m not in grouped:
            grouped[m] = {"madde": m, "baslik": d.metadata["baslik"], "parcalar": []}
        body = d.page_content.split("\n", 1)[-1]  # ilk satır "MADDE N - başlık", onu at
        grouped[m]["parcalar"].append((d.metadata["parca"], body))

    result = []
    for g in grouped.values():
        g["parcalar"].sort()  # parça sırasına diz: 0, 1, 2...
        metin = merge_parts(g["parcalar"])
        result.append({"madde": g["madde"], "baslik": g["baslik"], "metin": metin})
    return result


def show_sources(srcs):
    """Kaynakları gösterir: üstte kısa liste, altta her madde için açılır metin."""
    if not srcs:
        return
    st.caption("Kaynak: " + ", ".join(f"MADDE {s['madde']}" for s in srcs))
    for s in srcs:
        with st.expander(f"MADDE {s['madde']} - {s['baslik']}"):
            st.markdown(s["metin"])


EXAMPLES = [
    "Mazeret sınavına nasıl başvurabilirim?",
    "Derslere devam zorunluluğu nedir?",
    "Bir dönemde kaç ders alabilirim?",
    "Kaydımı dondurabilir miyim?",
    "Yemekhane kaçta açılıyor?",
]


@st.cache_data
def chunk_count():
    """ChromaDB'deki chunk sayısı. Sadece ilk açılışta sorulur, sonra önbellekten gelir."""
    return len(store.get(include=[])["ids"])


if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("⚙️ Sistem")
    st.markdown(
        f"- **LLM:** `{LLM_MODEL}` (Ollama)\n"
        f"- **Embedding:** `{EMBED_MODEL}`\n"
        f"- **Vektör DB:** ChromaDB, {chunk_count()} chunk\n"
        f"- **Retrieval:** en yakın {TOP_K} chunk"
    )
    st.caption("Her şey yerel çalışır, veri bilgisayardan çıkmaz.")

    st.header("💡 Örnek sorular")
    for q in EXAMPLES:
        if st.button(q, width="stretch"):
            st.session_state.pending = q

    st.divider()
    if st.button("🗑️ Sohbeti temizle", width="stretch"):
        st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        show_sources(msg.get("sources", []))

typed = st.chat_input("Örnek: Mazeret sınavına nasıl başvurulur?")
if question := typed or st.session_state.pop("pending", None):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Yönetmelik taranıyor..."):
            stream, docs = answer_stream(question)
        text = st.write_stream(stream)
        found = text.strip().strip('"') != NOT_FOUND
        refs = cited(text, to_sources(docs)) if found else []
        show_sources(refs)
    st.session_state.messages.append({"role": "assistant", "content": text, "sources": refs})