

import pyttsx3
from ai_engine.state import state


def speak(text):
    print("Mirror:", text)
    state["last_reply"] = text

    try:
        engine = pyttsx3.init()
        engine.setProperty("rate", 160)
        engine.say(str(text))
        engine.runAndWait()
        engine.stop()

    except Exception as e:
        print("Voice error:", e)
