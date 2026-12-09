import streamlit as st

from query import NOT_FOUND, answer

st.set_page_config(page_title="SAÜ Yönetmelik Asistanı", page_icon="🎓")
st.title("🎓 SAÜ Yönetmelik Asistanı")
st.caption("Ön Lisans ve Lisans Eğitim-Öğretim ve Sınav Yönetmeliği hakkında soru sorun.")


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
        metin = "\n\n[...]\n\n".join(body for _, body in g["parcalar"])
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


if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        show_sources(msg.get("sources", []))

if question := st.chat_input("Örnek: Mazeret sınavına nasıl başvurulur?"):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Yönetmelik taranıyor..."):
            text, docs = answer(question)
        found = text.strip().strip('"') != NOT_FOUND
        refs = to_sources(docs) if found else []
        st.markdown(text)
        show_sources(refs)
    st.session_state.messages.append({"role": "assistant", "content": text, "sources": refs})