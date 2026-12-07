from pathlib import Path

from docling.document_converter import DocumentConverter

PDF_PATH = Path("data/sau_yonetmelik.pdf")
MD_PATH = Path("data/sau_yonetmelik.md")

converter = DocumentConverter()
result = converter.convert(PDF_PATH)
markdown = result.document.export_to_markdown()

MD_PATH.write_text(markdown, encoding="utf-8")
print(f"{PDF_PATH} -> {MD_PATH} ({len(markdown)} karakter)")