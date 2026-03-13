import websockets
import json
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

WS_URL = (
    "wss://generativelanguage.googleapis.com/ws/"
    "google.ai.generativelanguage.v1beta.GenerativeService."
    f"BidiGenerateContent?key={API_KEY}"
)

MODEL = "models/gemini-2.5-flash-native-audio-preview-12-2025"


async def start_gemini_ws():

    ws = await websockets.connect(
        WS_URL,
        max_size=None,          # allow large audio frames
        ping_interval=None      # prevent auto disconnect
    )

    setup_message = {
        "setup": {
            "model": MODEL,
            "generationConfig": {
                "responseModalities": ["AUDIO"]
            },
            "systemInstruction": {
                "parts": [
                    {
                        "text": (
                            "You are Gyan AI Parent Assistant. "
                            "Speak in caring Hinglish tone. "
                            "Keep answers short and helpful."
                        )
                    }
                ]
            }
        }
    }

    await ws.send(json.dumps(setup_message))

    return ws
