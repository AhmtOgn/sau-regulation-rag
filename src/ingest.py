from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

from chunk import load_chunks
from config import CHROMA_DIR, COLLECTION_NAME, EMBED_MODEL


def main():
    chunks = load_chunks()
    ids = [f"madde-{c.metadata['madde']}-{c.metadata['parca']}" for c in chunks]

    embeddings = OllamaEmbeddings(model=EMBED_MODEL)
    store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=CHROMA_DIR,
    )

    store.reset_collection()
    store.add_documents(chunks, ids=ids)

    print(f"{len(chunks)} chunk '{COLLECTION_NAME}' koleksiyonuna yazıldı ({CHROMA_DIR}/)")


if __name__ == "__main__":
    main()