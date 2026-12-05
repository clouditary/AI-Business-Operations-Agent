import os 
from groq import AsyncGroq
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("GROQ_MODEL")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing in .env")

if not MODEL:
    raise ValueError(" GROQ_MODEL is missing in .env")

client = AsyncGroq(api_key=api_key)

async def generate_response(message:str)->str:
    response = await client.chat.completions.create(
        model= MODEL,

        messages=[
            {
                "role": "system",
                "content": (
                    "You are a helpful AI business assistant. "
                    "Give clear, accurate, and professional answers."
                ),
            },
            {
                "role": "user",
                "content": message,
            },
        ],

        temperature=0.7,
        max_completion_tokens=1000,

    )

    return response.choices[0].message.content or ""