
from sentence_transformers import SentenceTransformer
from backend.config import EMBEDDING_MODEL

model = SentenceTransformer(EMBEDDING_MODEL)


def generate_embeddings(texts):
    return model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=False
    ).tolist()


def generate_query_embedding(query):
    return generate_embeddings([query])[0]
