import os
from pydantic import SecretStr
from pydantic_settings import BaseSettings
from langchain_openai import ChatOpenAI

class Settings(BaseSettings):
    openai_key: SecretStr
    openai_chat_model: str = "gpt-4.1-mini"

    class Config:
        env_file = ".env",
        extra = "ignore"

settings = Settings()

llm = ChatOpenAI(
    model = settings.openai_chat_model,
    temperature = 0,
    api_key = settings.openai_key
)