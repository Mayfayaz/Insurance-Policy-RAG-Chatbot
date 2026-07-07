from pathlib import Path
from typing import List

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from app.vectorstore import save_documents_to_vectorstore


def load_pdf(file_path: Path) -> List[Document]:
    loader = PyPDFLoader(str(file_path))
    docs = loader.load()

    for doc in docs:
        doc.metadata["source"] = file_path.name
        if "page" in doc.metadata:
            doc.metadata["page"] = int(doc.metadata["page"]) + 1

    return docs


def split_documents(docs: List[Document]) -> List[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=900,
        chunk_overlap=180,
        separators=["\n\n", "\n", ".", " ", ""],
    )
    return splitter.split_documents(docs)


def ingest_pdf(file_path: Path) -> int:
    raw_docs = load_pdf(file_path)
    chunks = split_documents(raw_docs)
    save_documents_to_vectorstore(chunks)
    return len(chunks)
