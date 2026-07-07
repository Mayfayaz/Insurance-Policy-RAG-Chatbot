from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException

from app.config import settings
from app.ingest import ingest_pdf
from app.rag import answer_question
from app.schemas import ChatRequest, ChatResponse, SourceChunk, UploadResponse


app = FastAPI(
    title="Insurance Policy RAG Chatbot",
    description="Upload insurance PDFs and ask grounded coverage questions using Gemini, LangChain, and vector search.",
    version="1.0.0",
)


@app.get("/")
def health_check():
    return {
        "status": "ok",
        "message": "Insurance Policy RAG Chatbot is running.",
        "vector_db": settings.vector_db,
    }


@app.post("/upload", response_model=UploadResponse)
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    safe_filename = Path(file.filename).name
    destination = settings.upload_dir / safe_filename

    content = await file.read()
    destination.write_bytes(content)

    try:
        chunks_added = ingest_pdf(destination)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to ingest PDF: {exc}")

    return UploadResponse(
        filename=safe_filename,
        chunks_added=chunks_added,
        message="PDF uploaded and indexed successfully.",
    )


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    answer, docs = answer_question(request.question, top_k=request.top_k)

    sources = []
    for doc in docs:
        sources.append(
            SourceChunk(
                source=doc.metadata.get("source", "unknown document"),
                page=doc.metadata.get("page"),
                excerpt=doc.page_content[:500],
            )
        )

    return ChatResponse(
        question=request.question,
        answer=answer,
        sources=sources,
    )


@app.delete("/reset")
def reset_index():
    import shutil

    if settings.index_dir.exists():
        shutil.rmtree(settings.index_dir)
    if settings.upload_dir.exists():
        shutil.rmtree(settings.upload_dir)

    settings.index_dir.mkdir(parents=True, exist_ok=True)
    settings.upload_dir.mkdir(parents=True, exist_ok=True)

    return {"message": "Uploads and vector indexes reset successfully."}
