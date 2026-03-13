import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-2.5-flash")

def ask_gemini(user_text, system_prompt):
    response = model.generate_content(
        system_prompt + "\nParent Query: " + user_text
    )
    return response.text