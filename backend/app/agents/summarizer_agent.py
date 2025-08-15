from agents import Agent, function_tool
from loguru import logger

@function_tool
async def generate_summary(text: str) -> str:
    """
    Condense and explain 3GPP Rel17 technical content clearly and precisely.

    Args:
        text (str): Raw parsed text extracted from search results.

    Returns:
        str: Summary with clear explanations, focusing on compliance, concepts, and descriptions.
    """
    if not text.strip():
        return "No detailed content available to summarize."

    # The actual summarization is done by the agent LLM, so this function is a placeholder 
    # for illustration. The Agent instructions will guide the model accordingly.
    return text

summarizer_agent = Agent(
    name="SummarizerAgent",
    instructions=(
        "You are an expert technical summarizer knowledgeable about 3GPP Rel17. "
        "Your goal is to synthesize the provided detailed technical text into a concise, "
        "accurate, and user-friendly explanation. Highlight key points, conceptual clarifications, "
        "compliance details, and avoid ambiguity."
    ),
    model="gpt-4o-mini",
    tools=[generate_summary],
)
