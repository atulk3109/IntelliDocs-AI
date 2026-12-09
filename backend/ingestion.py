
from pypdf import PdfReader
from backend.config import CHUNK_SIZE, CHUNK_OVERLAP


def extract_pdf(file_path):
    reader = PdfReader(file_path)
    pages = []

    for number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if text.strip():
            pages.append({
                "page": number,
                "text": text
            })

    return pages


def chunk_text(text):
    chunks = []
    start = 0

    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))

        chunks.append(text[start:end])

        if end == len(text):
            break

        start = end - CHUNK_OVERLAP

    return chunks


def process_document(file_path):
    pages = extract_pdf(file_path)
    results = []

    for page in pages:
        chunks = chunk_text(page["text"])

        for index, chunk in enumerate(chunks):
            results.append({
                "source": str(file_path),
                "page": page["page"],
                "chunk_id": index,
                "text": chunk
            })

    return results
