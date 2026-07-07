from typing import List, Tuple

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.documents import Document
from langchain_core.prompts import PromptTemplate

from app.config import settings
from app.prompts import INSURANCE_RAG_SYSTEM_PROMPT
from app.vectorstore import load_vectorstore


def format_context(docs: List[Document]) -> str:
    blocks = []
    for i, doc in enumerate(docs, start=1):
        source = doc.metadata.get("source", "unknown document")
        page = doc.metadata.get("page", "unknown page")
        blocks.append(
            f"[Source {i}: {source}, page {page}]\n{doc.page_content}"
        )
    return "\n\n".join(blocks)


def retrieve_docs(question: str, top_k: int = 5) -> List[Document]:
    db = load_vectorstore()
    if db is None:
        return []

    retriever = db.as_retriever(search_kwargs={"k": top_k})
    return retriever.invoke(question)


def answer_question(question: str, top_k: int = 5) -> Tuple[str, List[Document]]:
    docs = retrieve_docs(question, top_k=top_k)

    if not docs:
        return (
            "No uploaded insurance documents were found. Please upload a policy PDF, handbook, or FAQ first.",
            [],
        )

    context = format_context(docs)

    prompt = PromptTemplate.from_template(INSURANCE_RAG_SYSTEM_PROMPT)
    formatted_prompt = prompt.format(context=context, question=question)

    llm = ChatGoogleGenerativeAI(
        model=settings.gemini_llm_model,
        google_api_key=settings.google_api_key,
        temperature=0.1,
    )

    response = llm.invoke(formatted_prompt)
    return response.content, docs
