
from sentence_transformers import CrossEncoder
from backend.config import RERANKER_MODEL

model = CrossEncoder(
    RERANKER_MODEL,
    device="cpu",
    max_length=512
)


def rerank_documents(query, documents, top_k=5):
    if not documents:
        return []

    pairs = [
        (query, document["text"])
        for document in documents
    ]

    scores = model.predict(
        pairs,
        batch_size=8,
        show_progress_bar=False
    )

    ranked = []

    for document, score in zip(documents, scores):
        ranked.append({
            **document,
            "rerank_score": float(score)
        })

    ranked.sort(
        key=lambda item: item["rerank_score"],
        reverse=True
    )

    return ranked[:top_k]
