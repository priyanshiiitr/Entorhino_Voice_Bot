import asyncio
import base64
from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

async def realtime_session():

    async with client.aio.live.connect(
        model="gemini-2.5-flash-native-audio-latest",
        config={
            "generation_config": {
                "response_modalities": ["AUDIO"]
            },
            "system_instruction": {
                "parts": [{"text": """
You are Gyan AI Parent Assistant.
Speak in caring Hinglish tone.
Keep replies short and helpful.
"""}]
            }
        }
    ) as session:

        yield session