from google import genai

from app.config import GEMINI_API_KEY, MODEL_NAME
from app.prompts.system_prompt import SYSTEM_PROMPT


client = genai.Client(
    api_key=GEMINI_API_KEY
)


def generate_response(message: str) -> str:

    prompt = f"""
{SYSTEM_PROMPT}

USER MESSAGE:
{message}
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
    )

    return response.text