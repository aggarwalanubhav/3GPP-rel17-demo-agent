from bs4 import BeautifulSoup
from loguru import logger

def parse_results(html_pages):
    """
    Extracts plain text content from raw HTML
    """
    logger.info("Parsing search results...")
    text_chunks = []
    for html in html_pages:
        if isinstance(html, Exception):
            continue
        soup = BeautifulSoup(html, "html.parser")
        paragraphs = [p.get_text(strip=True) for p in soup.find_all("p")]
        text_chunks.extend(paragraphs)
    return "\n".join(text_chunks[:20])  # First 20 paragraphs for demo
