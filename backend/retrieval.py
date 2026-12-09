
from backend.embeddings import generate_query_embedding
from backend.vector_store import search_vectors
from backend.keyword_search import keyword_search
from backend.reranker import rerank_documents
from backend.config import CANDIDATE_K, RRF_K


def chunk_key(chunk):
    return (
        chunk["source"],
        chunk["page"],
        chunk["chunk_id"]
    )


def reciprocal_rank_fusion(semantic, keyword):
    combined = {}

    for results in [semantic, keyword]:

        for rank, chunk in enumerate(results, start=1):

            key = chunk_key(chunk)

            if key not in combined:
                combined[key] = {
                    **chunk,
                    "rrf_score": 0.0
                }

            combined[key]["rrf_score"] += (
                1 / (RRF_K + rank)
            )

    return sorted(
        combined.values(),
        key=lambda item: item["rrf_score"],
        reverse=True
    )


def retrieve_documents(query, top_k=5):
    query_vector = generate_query_embedding(query)

    semantic_results = search_vectors(
        query_vector,
        limit=CANDIDATE_K
    )

    keyword_results = keyword_search(
        query,
        limit=CANDIDATE_K
    )

    combined = reciprocal_rank_fusion(
        semantic_results,
        keyword_results
    )

    return rerank_documents(
        query,
        combined[:20],
        top_k=top_k
    )
