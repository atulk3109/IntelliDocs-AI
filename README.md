# IntelliDocs AI

An AI-powered document knowledge assistant built using
Retrieval-Augmented Generation (RAG), hybrid information
retrieval, and locally hosted Large Language Models.

## Features

- PDF document ingestion and text chunking
- Semantic search using vector embeddings
- BM25 keyword-based retrieval
- Reciprocal Rank Fusion (RRF)
- Cross-encoder reranking
- Source citations and relevance filtering
- Context-aware query rewriting
- Persistent conversation history
- Local LLM inference
- React-based chat interface

## Architecture

User Interface (React)
        |
FastAPI Backend
        |
Contextual Query Rewriting
        |
Hybrid Retrieval (Semantic Search + BM25)
        |
Reciprocal Rank Fusion
        |
Cross-Encoder Reranking
        |
Context Construction
        |
Qwen 2.5 LLM (Ollama)
        |
Response and Source Citations

## Technology Stack

- Backend: Python, FastAPI
- Frontend: React.js, Vite, JavaScript
- LLM: Qwen 2.5 3B
- LLM Runtime: Ollama
- Embeddings: all-MiniLM-L6-v2
- Reranker: ms-marco-MiniLM-L-6-v2
- Vector Database: Qdrant
- Database: SQLite
- Document Processing: PyPDF

## Installation

### Prerequisites

- Python
- Node.js
- Ollama
- Git

### Clone the repository

    git clone https://github.com/atulk3109/IntelliDocs-AI.git
    cd IntelliDocs-AI

### Backend setup (Windows)

    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt

### Download the LLM

    ollama pull qwen2.5:3b

### Start the backend

Ensure Ollama is running, then execute:

    python -m uvicorn backend.api:app --host 127.0.0.1 --port 8000

API documentation:

    http://localhost:8000/docs

### Start the frontend

Open a separate terminal:

    cd frontend
    npm install
    npm run dev

Open the local URL displayed in the terminal.

## Current Limitations

- Designed as a local, single-user prototype.
- Response quality depends on document retrieval and
  the capabilities of the local language model.
- Whole-document summarization is not yet optimized.
- Some interface and response-generation issues remain
  under development.

## Future Improvements

- Whole-document summarization
- Real-time response streaming
- Automated RAG evaluation
- LLM performance monitoring
- Docker-based deployment

## Author

Atul Kumar
B.Tech Computer Science and Engineering
NIT Jamshedpur

GitHub: https://github.com/atulk3109
