from fastapi import FastAPI, WebSocket
import asyncio
import base64
import json
from gemini_service import ask_gemini
from prompt_manager import build_parent_system_prompt
from gemini_ws_bridge import start_gemini_ws

app = FastAPI()

@app.get("/health")
def health():
    return {"status": "running"}
@app.post("/parent_query")
def parent_query(query: str):

    child_context = """
    Name: Aarav
    Class: 6
    Math: 45/100
    Science: 78/100
    Attendance: 82%
    Teacher remark: Needs practice in fractions
    """

    system_prompt = build_parent_system_prompt(child_context)

    reply = ask_gemini(query, system_prompt)

    return {"reply": reply}

@app.websocket("/voice")
async def voice_chat(ws: WebSocket):

    await ws.accept()

    gemini = await start_gemini_ws()
    child_context = """
Student Name: Aarav
Class: 6
Math Score: 45 out of 100 (Weak)
Science Score: 78 out of 100 (Good)
Attendance: 82 percent
Teacher Remark: Needs more practice in fractions
"""
    await gemini.send(json.dumps({
    "realtimeInput": {
        "text": (
            "Remember this student progress information and use it to "
            "answer all upcoming parent questions:\n" + child_context
        )
    }
}))
    import time
    last_audio_time = time.time()
    turn_sent = False

    async def browser_to_gemini():
        nonlocal last_audio_time, turn_sent

        while True:
            try:
                audio = await asyncio.wait_for(ws.receive_bytes(), timeout=0.25)

                last_audio_time = time.time()
                turn_sent = False   # user speaking again

                b64 = base64.b64encode(audio).decode()

                msg = {
                    "realtimeInput": {
                        "audio": {
                            "data": b64,
                            "mimeType": "audio/pcm;rate=16000"
                        }
                    }
                }

                await gemini.send(json.dumps(msg))

            except asyncio.TimeoutError:

                # silence detection
                if not turn_sent and time.time() - last_audio_time > 0.9:

                    await gemini.send(json.dumps({
    "realtimeInput": {}
}))

                    turn_sent = True

    async def gemini_to_browser():
        async for message in gemini:

            try:
                data = json.loads(message)
            except:
                continue

            sc = data.get("serverContent")
            if not sc:
                continue

            mt = sc.get("modelTurn")
            if not mt:
                continue

            parts = mt.get("parts")
            if not parts:
                continue

            for p in parts:
                inline = p.get("inlineData")
                if inline and inline.get("data"):
                    audio_bytes = base64.b64decode(inline["data"])
                    await ws.send_bytes(audio_bytes)

    await asyncio.gather(
        browser_to_gemini(),
        gemini_to_browser()
    )