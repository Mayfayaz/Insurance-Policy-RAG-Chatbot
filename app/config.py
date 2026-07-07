from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    google_api_key: str = Field(..., alias="GOOGLE_API_KEY")

    vector_db: str = Field("faiss", alias="VECTOR_DB")

    upload_dir: Path = Field(Path("data/uploads"), alias="UPLOAD_DIR")
    index_dir: Path = Field(Path("data/indexes"), alias="INDEX_DIR")
    collection_name: str = Field("insurance_policy_docs", alias="COLLECTION_NAME")

    gemini_llm_model: str = Field("gemini-1.5-flash", alias="GEMINI_LLM_MODEL")
    gemini_embedding_model: str = Field("models/embedding-001", alias="GEMINI_EMBEDDING_MODEL")

    class Config:
        env_file = ".env"
        populate_by_name = True


settings = Settings()

settings.upload_dir.mkdir(parents=True, exist_ok=True)
settings.index_dir.mkdir(parents=True, exist_ok=True)
