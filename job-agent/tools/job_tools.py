import httpx
from langchain_core.tools import tool
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    adzuna_app_id: str
    adzuna_app_key: str

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()

@tool
def search_adzuna_jobs(query: str, location:str|None= None, country: str='gb')-> list[dict]:
    """search job listing from Adzuna"""
    url = f"https://api.adzuna.com/v1/api/jobs/{country}/search/1"

    params = {
        "app_id": settings.adzuna_app_id,
        "app_key": settings.adzuna_app_key,
        "what": query,
        #"where": location or "",
        "results_per_page": 20,
        "content-type": "application/json",
    }
    if location:
        params["where"] = location

    response = httpx.get(url, params=params, timeout=20)
    response.raise_for_status()
    print(f'azuna response: {response.json()}')


    return response.json().get("results")
