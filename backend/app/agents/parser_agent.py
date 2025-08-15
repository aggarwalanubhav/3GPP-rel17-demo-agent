from agents import Agent, function_tool
from bs4 import BeautifulSoup
from loguru import logger

@function_tool
def parse_html_results(html_snippets: list[str]) -> str:
    """
    Parse a list of HTML snippet strings to extract and clean 3GPP Rel17 relevant paragraphs.

    Args:
        html_snippets (list[str]): List of strings containing HTML or plain text snippets.

    Returns:
        str: Consolidated cleaned text summarizing the main points from the snippets.
    """
    extracted_paragraphs = []
    for snippet in html_snippets:
        try:
            soup = BeautifulSoup(snippet, "html.parser")
            paragraphs = [p.get_text(strip=True) for p in soup.find_all("p")]
            # If no <p> tags, treat snippet as text
            if not paragraphs:
                paragraphs = [snippet]
            extracted_paragraphs.extend(paragraphs)
        except Exception as e:
            logger.error(f"HTML parsing error: {e}")
            # Fallback to raw snippet
            if snippet: 
                extracted_paragraphs.append(snippet)
    if not extracted_paragraphs:
        return "No relevant content found in the search results."
    return "\n".join(extracted_paragraphs[:25])  # Limit to first 25 paragraphs

parser_agent = Agent(
    name="ParserAgent",
    instructions=(
        "You are a precise and detail-oriented text parser specialized in telecom "
        "and 3GPP Rel17 documentation. Given raw search result snippets containing HTML or text, "
        "extract accurate, relevant, and clean paragraphs related to 3GPP Rel17 specifications. "
        "Your response should be well-structured text, excluding unrelated or advertising content. "
    ),
    model="gpt-4o-mini",
    tools=[parse_html_results],
)
