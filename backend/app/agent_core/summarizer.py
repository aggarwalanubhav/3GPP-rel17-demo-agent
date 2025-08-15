import openai
from config.settings import OPENAI_API_KEY, MODEL_NAME

openai.api_key = OPENAI_API_KEY

async def summarize_text(content: str) -> str:
    """
    Uses OpenAI to summarize text into an answer
    """
    if not content.strip():
        return "I couldn't find relevant information."
    response = await openai.ChatCompletion.acreate(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": "Summarize the following 3GPP related content for the user clearly."},
            {"role": "user", "content": content}
        ],
        temperature=0.5,
    )
    return response.choices[0].message.content
