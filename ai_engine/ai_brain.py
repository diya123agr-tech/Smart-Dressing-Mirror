import os
import time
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
    "Always reply in simple English, in 1-2 short sentences, "
    "because your answer will be spoken aloud. "
    "Do not use emojis, asterisks or special symbols."
)

# Pehla model ka quota khatam ho to doosra try hoga (har model ka alag quota hai)
MODELS = ["gemini-3.8-flash", "gemini-3.5-flash-lite"]


def ask_ai(message):
    for model in MODELS:
        # 503 (busy) pe ek baar dobara, 429/404 pe seedha agle model par
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=message,
                    config=types.GenerateContentConfig(system_instruction=SYSTEM),
                )
                return response.text
            except Exception as e:
                err = str(e)
                print(f"[{model}] failed: {err[:120]}")
                if "503" in err or "UNAVAILABLE" in err:
                    time.sleep(1.5)
                    continue
                break   # 429 quota, 404 model band: retry se request waste hoti hai
    return "Sorry, my AI brain is not available right now, but my basic commands still work."


if __name__ == "__main__":
    while True:
        msg = input("You: ")
        if msg.lower() in ["exit", "quit"]:
            break
        print("Mirror:", ask_ai(msg))
