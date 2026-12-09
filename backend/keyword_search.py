
import re
from rank_bm25 import BM25Okapi
from backend.vector_store import get_all_chunks


def tokenize(text):
    return re.findall(r"\w+", text.lower())


def keyword_search(query, limit=15):
    chunks = get_all_chunks()

    if not chunks:
        return []

    corpus = [
        tokenize(chunk["text"])
        for chunk in chunks
    ]

    if not any(corpus):
        return []

    bm25 = BM25Okapi(corpus)

    query_tokens = tokenize(query)

    if not query_tokens:
        return []

    scores = bm25.get_scores(query_tokens)

    query_words = set(query_tokens)

    matching = [
        i for i in range(len(chunks))
        if query_words.intersection(corpus[i])
    ]

    ranked = sorted(
        matching,
        key=lambda i: scores[i],
        reverse=True
    )[:limit]

    return [
        {
            **chunks[i],
            "bm25_score": float(scores[i])
        }
        for i in ranked
    ]
