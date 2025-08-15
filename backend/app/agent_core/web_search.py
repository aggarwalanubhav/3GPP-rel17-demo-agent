import aiohttp
from config.settings import SEARCH_TIMEOUT
from loguru import logger

async def fetch(session, url):
    async with session.get(url, timeout=SEARCH_TIMEOUT) as resp:
        return await resp.text()

async def search_web(query: str):
    """
    Simple async search stub — Replace with proper search API or scraping
    """
    logger.info(f"Searching the web for: {query}")
    sources = [
        f"https://www.3gpp.org/?searchword={query}&searchphrase=all",
        f"https://www.sharetechnote.com/?q={query}"
    ]
    async with aiohttp.ClientSession() as session:
        tasks = [fetch(session, url) for url in sources]
        return await asyncio.gather(*tasks, return_exceptions=True)
