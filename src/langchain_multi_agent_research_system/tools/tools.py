"""Tools the agents use: Tavily web search and page scraping."""
from langchain.tools import tool
import requests
from dotenv import load_dotenv
from tavily import TavilyClient
from rich import print
from bs4 import BeautifulSoup
from readability import Document
import trafilatura
import re
import os


load_dotenv()

tavily=TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def web_search(query: str) -> str:
    """Search the web for recent and reliable information on a topic. Returns Titles, URLs and details"""
    results = tavily.search(query=query, max_results=5)

    out = []

    for r in results['results']:
        out.append(
            f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content'][:300]}\n"
        )

    return "\n----\n".join(out)



@tool
def scrape_url(url: str) -> str:
    """
    Scrape and extract clean readable content fro a URL.
    Uses multiple extraction strategies for better reliability.

    Args:
        url (str): _description_

    Returns:
        str: _description_
    """

    headers = {
        "User-Agent": (
            "Mozilla/5.0(Windows NT 11; Win64; x64)"
            "AppleWebkit/537.36(KHTML, like Gecko)"
            "Chrome/124.0 Safari/537.36"
        ),
        "Accept-Language":"en-US,en;q=0.9",
        "Referer": "https://www.google.com/",
    }

    try:
        #---- Fetch Page ---------------------------------
        response = requests.get(
            url,
            headers=headers,
            timeout=15
        )

        response.raise_for_status()

        html = response.text

        #------Strategey 1 -> trafilatura (Best for articles/blogs)
        extracted = trafilatura.extract(
            html,
            include_comments=False,
            include_tables=False
        )

        if extracted and len(extracted.strip()) > 200:
              cleaned = re.sub(r'\s+',' ',extracted)
              return cleaned[:5000]

        #-----------------------------------------------
        # Strategy 2 -> readability

        doc = Document(html)
        clean_html = doc.summary()

        soup = BeautifulSoup(clean_html, "html.parser")

        for tag in soup([
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "aside",
            "form"
        ]):
             tag.decompose()

        text = soup.get_text(separator=" ", strip=True)

        if text and len(text.strip()) > 200:
             cleaned = re.sub(r'\s+', ' ', text)
             return cleaned[:5000]

        #-----------------------------------------------
        # strategy 3 fallback full page extraction

        soup = BeautifulSoup(html, "html.parser")

        for tag in soup([
                    "script",
                    "style",
                    "nav",
                    "footer",
                    "header",
                    "aside",
                    "form"
                ]):
                    tag.decompose()

        text = soup.get_text(separator=" ", strip=True)

        cleaned = re.sub(r'\s+', ' ', text)

        if cleaned:
             return cleaned[:5000]

        return "Could not extract meaningful content from the page."

    except requests.exceptions.Timeout:
         return "Request timed out while scraping the url."

    except requests.exceptions.HTTPError as e:
         # Some sites refuse scripts (e.g. 403). Ask Tavily for the page instead.
         try:
              results = tavily.extract(urls=url)["results"]
         except Exception as tavily_error:
              return f"HTTP error occurred: {e}. Tavily extract also failed: {tavily_error}"

         if results and results[0].get("raw_content"):
              return re.sub(r'\s+', ' ', results[0]["raw_content"])[:5000]

         return f"HTTP error occurred: {e}. Tavily could not extract the page either."

    except Exception as e:
         return f"Could not scrape URL: {str(e)}"