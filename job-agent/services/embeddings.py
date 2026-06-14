from pydantic import SecretStr
from pydantic_settings import BaseSettings
from langchain_openai import OpenAIEmbeddings

class Settings(BaseSettings):
    openai_embedding_model: str = "text-embedding-3-small",
    openai_key: SecretStr

    class Config:
        env_file = ".env",
        extra = "ignore"

settings = Settings()
embedding_model= OpenAIEmbeddings(
    model=settings.openai_embedding_model,
    api_key = settings.openai_key
)

def embed_text(text: str) -> list[float]:
    return embedding_model.embed_query(text)