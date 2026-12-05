import speech_recognition as sr
recognizer = sr.Recognizer()

import speech_recognition as sr

import speech_recognition as sr

recognizer = sr.Recognizer()
recognizer.dynamic_energy_threshold = True
recognizer.pause_threshold = 0.8       # bolna khatam hone ke baad kitna ruke
recognizer.energy_threshold = 300

mic = sr.Microphone()

with mic as source:
    print("Calibrating mic, 1 second chup raho...")
    recognizer.adjust_for_ambient_noise(source, duration=1.5)
    # calibration ke baad threshold thoda kam karo taaki halki awaaz bhi pakde
    recognizer.energy_threshold = max(150, recognizer.energy_threshold * 0.7)

def listen(timeout=5):
    with mic as source:
        try:
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=7)
            text = recognizer.recognize_google(audio, language="en-IN")
            print("You said:", text)
            return text
        except Exception:
            return None
recognizer = sr.Recognizer()
mic = sr.Microphone()

# Ek baar noise calibrate
with mic as source:
    recognizer.adjust_for_ambient_noise(source, duration=1)

def listen(timeout=5):
    with mic as source:
        try:
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=7)
            text = recognizer.recognize_google(audio, language="en-IN")
            print("You said:", text)
            return text
        except Exception:
            return None
if __name__ == "__main__":
    listen()
    