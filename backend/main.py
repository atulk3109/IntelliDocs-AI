
from backend.ingestion import process_document
from backend.embeddings import generate_embeddings
from backend.vector_store import (
    initialize_collection,
    store_chunks
)
from backend.config import DOCUMENT_DIR
from backend.rag import generate_answer
import time

print("Initializing vector database...")
initialize_collection()

print("Processing PDF...")
chunks = process_document(
    DOCUMENT_DIR / "sample.pdf"
)

if not chunks:
    raise SystemExit("No text found in PDF.")

print("Generating embeddings...")
texts = [chunk["text"] for chunk in chunks]
embeddings = generate_embeddings(texts)

store_chunks(chunks, embeddings)

print("\nIntelliDocs AI is ready!")
print("Type 'exit' to quit.")

while True:
    question = input("\nYou: ").strip()

    if question.lower() == "exit":
        break

    if not question:
        continue

    print("\nGenerating answer...")

    start = time.perf_counter()

    try:
        result = generate_answer(question)

        print("\nAI:", result["answer"])

        print("\nRetrieved sources:")

        for source in result["sources"]:
            print(
                f"[{source['id']}] "
                f"{source['document']} | "
                f"Page {source['page']} | "
                f"Similarity: {source['score']}"
            )

        elapsed = time.perf_counter() - start

        print(f"\nResponse time: {elapsed:.2f}s")

    except Exception as error:
        print("Error:", error)
