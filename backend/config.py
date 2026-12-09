from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DOCUMENT_DIR = BASE_DIR / "documents"

CHUNK_SIZE = 500
CHUNK_OVERLAP = 100

EMBEDDING_MODEL = "all-MiniLM-L6-v2"
LLM_MODEL = "qwen2.5:3b"
RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"

CANDIDATE_K = 15
RRF_K = 60
MIN_RERANK_SCORE = 0.0
MAX_GENERATION_TOKENS = 512
DATABASE_PATH = BASE_DIR / "chat_history.db"

MAX_HISTORY_MESSAGES = 6