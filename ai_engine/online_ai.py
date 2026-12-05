import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY .env file mein nahi mili")

client = genai.Client(api_key=api_key)

SYSTEM = (
    "You are a friendly Smart Dressing Mirror AI assistant. "
    "Reply in the same language the user speaks (Hindi/Hinglish/English). "
    "Keep answers short, 1-2 sentences, because they will be spoken aloud."
)

def ask_ai(message):
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=message,
            config=types.GenerateContentConfig(system_instruction=SYSTEM),
        )
        return response.text
    except Exception as e:
        return f"AI Error: {e}"

if __name__ == "__main__":
    while True:
        msg = input("You: ")
        if msg.lower() in ["exit", "quit"]:
            break
        print("Mirror:", ask_ai(msg))
        