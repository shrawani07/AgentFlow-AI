"""Tavily web search."""
import os
from tavily import TavilyClient

def web_search(query: str, client=None) -> list[dict]:
    client = client or TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
    res = client.search(query[:390], max_results=5, timeout=30)
    return [{"title": r.get("title") or r["url"], "url": r["url"], "content": r["content"][:2000]}
            for r in res.get("results", [])
            if r.get("url") and r.get("content") and r.get("score", 1) >= 0.3]
