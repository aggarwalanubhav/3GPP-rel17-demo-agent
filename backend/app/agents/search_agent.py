import os
from agents import Agent, Runner, function_tool
import httpx
from loguru import logger
import asyncio

@function_tool
async def google_custom_search_optimized(query: str) -> list[str]:
    """
    Optimized Google Custom Search with better error handling and retries, using an async HTTP client.
    """
    logger.info(f"[SearchAgent] Starting search for: {query}")
    
    api_key = os.getenv("SEARCH_API_KEY")
    cx = os.getenv("SEARCH_ENGINE_ID")
    
    if not api_key or not cx:
        logger.error("Missing search API credentials")
        return [f"Configuration Error: Please check SEARCH_API_KEY and SEARCH_ENGINE_ID in your .env file"]

    search_queries = [
        f"{query} 3GPP Release 17",
        f"{query} 5G NR",
        query
    ]
    
    search_url = "https://www.googleapis.com/customsearch/v1"
    
    async with httpx.AsyncClient() as client:
        for attempt, search_query in enumerate(search_queries):
            try:
                logger.info(f"[SearchAgent] Attempt {attempt + 1}: Searching for '{search_query}'")
                
                params = {
                    "key": api_key,
                    "cx": cx,
                    "q": search_query,
                    "num": 5
                }
                
                logger.info("[SearchAgent] Preparing to send request to Google...")
                response = await client.get(search_url, params=params, timeout=15.0)
                logger.info(f"[SearchAgent] Received response with status: {response.status_code}")
                response.raise_for_status()  # Raise an exception for bad status codes
                
                res = response.json()
                items = res.get("items", [])
                logger.info(f"[SearchAgent] Found {len(items)} results for attempt {attempt + 1}")
                
                if items:
                    results = []
                    for item in items:
                        snippet = item.get("snippet", "").replace("\n", " ")
                        link = item.get("link", "")
                        title = item.get("title", "")
                        results.append(f"Title: {title}\nContent: {snippet}\nSource: {link}\n---")
                    return results
                
                await asyncio.sleep(0.5)
                
            except httpx.TimeoutException:
                logger.error(f"[SearchAgent] Attempt {attempt + 1} timed out.")
            except httpx.RequestError as e:
                logger.error(f"[SearchAgent] Attempt {attempt + 1} failed with a network error: {e}")
            except httpx.HTTPStatusError as e:
                logger.error(f"[SearchAgent] Attempt {attempt + 1} failed with a status error: {e.response.status_code} - {e.response.text}")
            except Exception as e:
                logger.error(f"[SearchAgent] Attempt {attempt + 1} failed with an unexpected error: {e}")

            if attempt < len(search_queries) - 1:
                await asyncio.sleep(1)

    return ["No search results found. Please try a different query or check your internet connection."]

# Enhanced agent with better instructions
search_agent = Agent(
    name="SearchAgent",
    instructions=(
        "You are a specialized 3GPP Rel17 search expert. Your mission is to find the most "
        "accurate, official, and comprehensive information about 3GPP Release 17 specifications "
        "and gain understanding of the relevant concepts. Your task is to perform detailed web searches "
        "to gather relevant documents, summaries, and data from official and trusted "
        "resources such as the 3GPP website, Sharetechnote, and related technical portals. "
        "Use the google_custom_search_optimized function to retrieve results. "
        "Return comprehensive and focused search results as a list of strings."
    ),
    model="gpt-4o-mini",
    tools=[google_custom_search_optimized],
)
