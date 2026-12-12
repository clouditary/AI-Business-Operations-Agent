import os
from dotenv import load_dotenv
from tavily import TavilyClient 


load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

if not TAVILY_API_KEY:
    raise ValueError ("TAVILY_API_KEY is missing in .env")

client = TavilyClient(
    api_key=TAVILY_API_KEY

)


def web_search(query:str, max_results:int = 5):
    max_results = max(1 , min(max_results,10))

    response = client.search(query=query,max_results=max_results,search_depth="basic")

    results = []

    for item in response.get("results",[]):
        results.append({
            "title": item.get("title") or "",
            "content": item.get("content") or "",
            "url": item.get ("url") or ""
        })

    return results