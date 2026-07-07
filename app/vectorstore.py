from pathlib import Path
from typing import List

from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_chroma import Chroma

from app.config import settings


def get_embeddings():
    return GoogleGenerativeAIEmbeddings(
        model=settings.gemini_embedding_model,
        google_api_key=settings.google_api_key,
    )


def get_faiss_path() -> Path:
    return settings.index_dir / "faiss"


def get_chroma_path() -> Path:
    return settings.index_dir / "chroma"


def load_vectorstore():
    embeddings = get_embeddings()

    if settings.vector_db.lower() == "chroma":
        return Chroma(
            collection_name=settings.collection_name,
            embedding_function=embeddings,
            persist_directory=str(get_chroma_path()),
        )

    faiss_path = get_faiss_path()
    if faiss_path.exists():
        return FAISS.load_local(
            str(faiss_path),
            embeddings,
            allow_dangerous_deserialization=True,
        )

    return None


def save_documents_to_vectorstore(documents: List[Document]):
    embeddings = get_embeddings()

    if settings.vector_db.lower() == "chroma":
        db = Chroma(
            collection_name=settings.collection_name,
            embedding_function=embeddings,
            persist_directory=str(get_chroma_path()),
        )
        db.add_documents(documents)
        return db

    existing = load_vectorstore()
    if existing is None:
        db = FAISS.from_documents(documents, embeddings)
    else:
        existing.add_documents(documents)
        db = existing

    db.save_local(str(get_faiss_path()))
    return db
