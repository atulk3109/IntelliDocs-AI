from backend.database import (
    initialize_database,
    create_conversation,
    save_message,
    get_history,
    list_conversations,
    conversation_exists,
    delete_conversation
)

from backend.memory import rewrite_question
from backend.config import MAX_HISTORY_MESSAGES
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from pathlib import Path
import time

from backend.config import DOCUMENT_DIR
from backend.schemas import ChatRequest
from backend.ingestion import process_document
from backend.embeddings import generate_embeddings
from backend.vector_store import (
    initialize_collection,
    store_chunks,
    list_documents,
    delete_document_vectors
)
from backend.rag import generate_answer


@asynccontextmanager
async def lifespan(app: FastAPI):
    DOCUMENT_DIR.mkdir(exist_ok=True)
    initialize_collection()
    initialize_database()
    yield


app = FastAPI(
    title="IntelliDocs AI",
    description="Enterprise AI Knowledge Assistant",
    version="1.0.0",
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174"
    ],
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/")
def home():
    return {
        "application": "IntelliDocs AI",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/upload")
def upload_document(file: UploadFile = File(...)):
    filename = Path(file.filename or "").name

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    file_path = DOCUMENT_DIR / filename

    if file_path.exists():
        raise HTTPException(
            status_code=409,
            detail="A file with this name already exists."
        )

    content = file.file.read(20 * 1024 * 1024 + 1)

    if len(content) > 20 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Maximum file size is 20 MB."
        )

    try:
        file_path.write_bytes(content)

        chunks = process_document(file_path)

        if not chunks:
            raise ValueError("No readable text found.")

        texts = [chunk["text"] for chunk in chunks]
        embeddings = generate_embeddings(texts)

        store_chunks(chunks, embeddings)

        return {
            "message": "Document indexed successfully",
            "filename": filename,
            "chunks": len(chunks)
        }

    except Exception:
        delete_document_vectors(file_path)
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=422,
            detail="Document could not be processed."
        )



@app.post("/chat")
def chat(request: ChatRequest):
    start = time.perf_counter()

    conversation_id = request.conversation_id

    if conversation_id:
        if not conversation_exists(conversation_id):
            raise HTTPException(
                status_code=404,
                detail="Conversation not found."
            )
    else:
        conversation_id = create_conversation(
            request.question[:60]
        )

    try:
        history = get_history(
            conversation_id,
            MAX_HISTORY_MESSAGES
        )

        rewritten_question = rewrite_question(
            request.question,
            history
        )

        result = generate_answer(
            rewritten_question,
            request.top_k
        )

        result["response_time"] = round(
            time.perf_counter() - start, 2
        )

        result["conversation_id"] = conversation_id
        result["rewritten_question"] = rewritten_question

        save_message(
            conversation_id,
            "user",
            request.question
        )

        save_message(
            conversation_id,
            "assistant",
            result["answer"],
            {
                "sources": result["sources"],
                "responseTime": result["response_time"],
                "relevance": result.get("relevance"),
                "citationValid": result.get("citation_valid"),
                "rewrittenQuestion": rewritten_question
            }
        )

        return result

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Unable to process the conversation."
        )


@app.get("/documents")
def get_documents():
    documents = [
        Path(source).name
        for source in list_documents()
    ]

    return {
        "total": len(documents),
        "documents": documents
    }


@app.delete("/documents/{filename}")
def delete_document(filename: str):
    if Path(filename).name != filename:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename."
        )

    file_path = DOCUMENT_DIR / filename

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    delete_document_vectors(file_path)
    file_path.unlink()

    return {
        "message": "Document deleted successfully",
        "filename": filename
    }

@app.get("/conversations")
def get_conversations():
    return {
        "conversations": list_conversations()
    }


@app.get("/conversations/{conversation_id}")
def get_conversation(conversation_id: str):

    if not conversation_exists(conversation_id):
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    return {
        "conversation_id": conversation_id,
        "messages": get_history(
            conversation_id,
            limit=10000
        )
    }


@app.delete("/conversations/{conversation_id}")
def remove_conversation(conversation_id: str):

    if not conversation_exists(conversation_id):
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    delete_conversation(conversation_id)

    return {
        "message": "Conversation deleted successfully"
    }

