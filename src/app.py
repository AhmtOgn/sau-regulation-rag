import streamlit as st

from query import answer, sources

st.set_page_config(page_title="SAÜ Yönetmelik Asistanı", page_icon="🎓")
st.title("🎓 SAÜ Yönetmelik Asistanı")
st.caption("Ön Lisans ve Lisans Eğitim-Öğretim ve Sınav Yönetmeliği hakkında soru sorun.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            with st.expander("Kaynak maddeler"):
                st.markdown("\n".join(f"- {s}" for s in msg["sources"]))

if question := st.chat_input("Örnek: Mazeret sınavına nasıl başvurulur?"):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Yönetmelik taranıyor..."):
            text, docs = answer(question)
        refs = sources(docs)
        st.markdown(text)
        with st.expander("Kaynak maddeler"):
            st.markdown("\n".join(f"- {s}" for s in refs))
    st.session_state.messages.append({"role": "assistant", "content": text, "sources": refs})
