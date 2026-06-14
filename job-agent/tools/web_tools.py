import httpx
from bs4 import BeautifulSoup
from langchain_core.tools import tool

@tool
def fetch_page_text(url:str) -> str:
    """Fetch readable text from a web page"""

    response = httpx.get(url, timeout=20, headers={'User-Agent': 'Mozilla/5.0'})
    response.raise_for_status()

    soup = BeautifulSoup(response.text, 'html.parser')

    for tag in soup(['script', 'style', 'nav', 'footer']):
        tag.decompose()

    return soup.get_text(separator="\n", strip=True)