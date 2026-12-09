import re
from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

MD_PATH = Path("data/sau_yonetmelik.md")
ARTICLE_PATTERN = re.compile(r"^MADDE (\d+)\s*-", re.MULTILINE)
# Docling, MADDE 17'nin başlığını bölüm başlığının devamıyla birleştirdi; elle düzeltiyoruz.
TITLE_FIXES = {17: "Derslerin yapılma ilkeleri"}


def last_line(text):
    """Metnin son dolu satırını döndürür."""
    return text.rstrip().rsplit("\n", 1)[-1].strip()


def split_articles(text):
    """Markdown metnini maddelere böler: [{madde, baslik, metin}, ...]"""
    matches = list(ARTICLE_PATTERN.finditer(text))
    articles = []
    for i, match in enumerate(matches):
        start = match.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)

        title = last_line(text[:start]).removeprefix("## ")

        lines = text[start:end].rstrip().split("\n")
        if i + 1 < len(matches):
            lines.pop()  # sonraki maddenin başlığı
        while lines and (lines[-1].startswith("## ") or not lines[-1].strip()):
            lines.pop()  # boş satırlar ve bölüm başlıkları

        madde = int(match.group(1))
        articles.append({
            "madde": madde,
            "baslik": TITLE_FIXES.get(madde, title),
            "metin": "\n".join(lines),
        })
    return articles


def load_chunks(chunk_size=1200, chunk_overlap=150):
    """Maddeleri LangChain ile parçalar, her parçaya başlık ve metadata ekler."""
    text = MD_PATH.read_text(encoding="utf-8")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size, chunk_overlap=chunk_overlap
    )

    chunks = []
    for article in split_articles(text):
        header = f"MADDE {article['madde']} - {article['baslik']}"
        pieces = splitter.split_text(article["metin"])
        for i, piece in enumerate(pieces):
            chunks.append(Document(
                page_content=f"{header}\n{piece}",
                metadata={"madde": article["madde"], "baslik": article["baslik"], "parca": i},
            ))
    return chunks


if __name__ == "__main__":
    chunks = load_chunks()
    sizes = [len(c.page_content) for c in chunks]
    print(f"{len(chunks)} chunk, en kısa {min(sizes)}, en uzun {max(sizes)} karakter")
    print("-" * 40)
    print(chunks[6].page_content[:400])
    print(chunks[6].metadata)