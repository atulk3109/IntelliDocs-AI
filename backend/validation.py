
import re
from backend.config import MIN_RERANK_SCORE


def filter_relevant_documents(documents):
    return [
        document
        for document in documents
        if document["rerank_score"] >= MIN_RERANK_SCORE
    ]


def extract_citations(answer):
    citations = re.findall(r"\[(\d+)\]", answer)

    return sorted(set(int(c) for c in citations))


def validate_citations(answer, sources):
    citations = extract_citations(answer)

    valid_ids = {
        source["id"] for source in sources
    }

    invalid = [
        citation
        for citation in citations
        if citation not in valid_ids
    ]

    return {
        "valid": bool(citations) and not invalid,
        "citations": citations,
        "invalid_citations": invalid
    }


def get_relevance_level(documents):
    if not documents:
        return "insufficient"

    best_score = max(
        doc["rerank_score"] for doc in documents
    )

    if best_score >= 5:
        return "high"

    if best_score >= 2:
        return "medium"

    return "low"
