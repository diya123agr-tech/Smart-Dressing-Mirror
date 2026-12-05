
import time

from ai_engine.voice_input import listen
from ai_engine.voice_output import speak
from ai_engine.ai_brain import ask_ai
from ai_engine import music_player as music
from ai_engine import reminders
from ai_engine.state import state
from ai_engine.ui_server import start_ui
from hardware.hardware_controller import HardwareController


WAKE_WORDS = [
    "hello mirror",
    "hello mera",
    "hello mere",
    "hello miror",
    "hey mirror",
    "hello meera",
    "hello mirra"
]

ACTIVE_SECONDS = 20
_pending_timer = False


# Automatic getting-ready voice alerts
GETTING_READY_ALERTS = {
    60: "You are taking time. Please get ready.",
    180: "Hurry up, you are getting late.",
    300: "Please finish getting ready.",
    420: "It's time to get ready to leave.",
    600: "Time to leave!"
}

NEXT_ALERT = {
    60: 180,
    180: 300,
    300: 420,
    420: 600,
    600: None
}


def understand_command(text):
    c = text.lower().strip()

    if "timer" in c:
        return "TIMER"

    if any(x in c for x in [
        "my reminders", "show reminders",
        "list reminders", "what are my reminders"
    ]):
        return "LIST_REMINDERS"

    if any(x in c for x in ["remind", "alarm", "meeting", "yaad", "yad"]):
        return "REMINDER"

    if any(x in c for x in [
        "light on", "lights on", "turn on light",
        "switch on light", "light jalao", "light chalu"
    ]):
        return "LIGHT_ON"

    if any(x in c for x in [
        "light off", "lights off", "turn off light",
        "switch off light", "light band"
    ]):
        return "LIGHT_OFF"

    if any(x in c for x in [
        "mirror on", "turn on mirror",
        "switch on mirror", "mirror chalu"
    ]):
        return "MIRROR_ON"

    if any(x in c for x in [
        "mirror off","mirror of", "turn off mirror",
        "switch off mirror", "mirror band"
    ]):
        return "MIRROR_OFF"

    if any(x in c for x in [
        "increase brightness", "brightness up", "brightness badhao"
    ]):
        return "BRIGHTNESS_UP"

    if any(x in c for x in [
        "decrease brightness", "brightness down", "brightness kam"
    ]):
        return "BRIGHTNESS_DOWN"

    if any(x in c for x in [
        "stop music", "music stop", "music off",
        "music band", "stop the music", "stop song"
    ]):
        return "MUSIC_STOP"

    if any(x in c for x in [
        "next song", "next music", "switch music",
        "change song", "change music"
    ]):
        return "MUSIC_NEXT"

    if ("play" in c and "music" in c) or any(
        x in c for x in ["start music", "music start", "music on", "gaana"]
    ) or c == "music":
        return "MUSIC_PLAY"

    if "bluetooth" in c:
        if any(x in c for x in ["off", "band", "disable"]):
            return "BT_OFF"
        return "BT_ON"

    if "stop listening" in c or c == "exit":
        return "EXIT"

    return "UNKNOWN"


def check_getting_ready_timer():
    if not state["getting_ready"] or not state["mirror"]:
        return

    elapsed = int(time.monotonic() - state["getting_ready_start"])
    state["getting_ready_elapsed"] = elapsed

    next_alert = state["getting_ready_next_alert"]

    # All scheduled alerts have already been delivered
    if next_alert is None:
        return

    if elapsed < next_alert:
        return

    message = GETTING_READY_ALERTS.get(next_alert)

    # Update next alert before speaking
    state["getting_ready_next_alert"] = NEXT_ALERT.get(next_alert)

    if message:
        speak(message)


def run_command(text, hardware):
    global _pending_timer

    if _pending_timer and any(ch.isdigit() for ch in text):
        _pending_timer = False
        speak(reminders.add_timer(text))
        return True

    result = understand_command(text)
    print("AI Intent:", result)

    if result == "LIGHT_ON":
        hardware.light_on()
        speak("Light is on")

    elif result == "LIGHT_OFF":
        hardware.light_off()
        speak("Light is off")

    elif result == "MIRROR_ON":
        hardware.mirror_on()
        speak("Mirror is on")

    elif result == "MIRROR_OFF":
        hardware.mirror_off()
        speak("Mirror is off")

    elif result == "BRIGHTNESS_UP":
        hardware.brightness_up()
        speak("Brightness increased")

    elif result == "BRIGHTNESS_DOWN":
        hardware.brightness_down()
        speak("Brightness decreased")

    elif result == "MUSIC_PLAY":
        speak("Playing music" if music.play_music()
              else "I could not find any songs")

    elif result == "MUSIC_NEXT":
        speak("Next song" if music.next_music()
              else "I could not find any songs")

    elif result == "MUSIC_STOP":
        music.stop_music()
        speak("Music stopped")

    elif result == "TIMER":
        reply = reminders.add_timer(text)
        _pending_timer = reply.startswith("Please say how long")
        speak(reply)

    elif result == "REMINDER":
        speak(reminders.add_reminder(text))

    elif result == "LIST_REMINDERS":
        speak(reminders.list_text())

    elif result == "BT_ON":
        state["bluetooth"] = True
        speak("Bluetooth is on")

    elif result == "BT_OFF":
        state["bluetooth"] = False
        speak("Bluetooth is off")

    elif result == "EXIT":
        speak("Goodbye")
        return False

    else:
        if len(text.split()) < 3:
            speak("Sorry, I did not understand. Please say it again.")
        else:
            speak(ask_ai(text))

    return True


def start_assistant():
    print("\n================================")
    print(" SMART DRESSING MIRROR AI")
    print("================================")

    start_ui()
    hardware = HardwareController()

    # Start timer automatically when the project starts
    state["mirror"] = True
    state["getting_ready"] = True
    state["getting_ready_start"] = time.monotonic()
    state["getting_ready_elapsed"] = 0
    state["getting_ready_next_alert"] = 60

    speak("Mirror is ready. Say hello mirror.")

    active_until = 0

    try:
        while True:
            for task in reminders.check_due():
                speak("Reminder. " + task)

            music.tick()

            check_getting_ready_timer()

            heard = listen(timeout=1)

            # Update timer after microphone listening
            check_getting_ready_timer()

            if not heard:
                continue

            state["last_heard"] = heard
            h = heard.lower()

            wake = next(
                (w for w in WAKE_WORDS if w in h),
                None
            )

            if wake:
                rest = h.split(wake, 1)[1].strip()

                if not rest:
                    speak("Yes, how can I help?")
                    active_until = time.time() + ACTIVE_SECONDS
                    continue

                command = rest

            elif time.time() < active_until:
                command = h

            else:
                continue

            if not run_command(command, hardware):
                break

            active_until = time.time() + ACTIVE_SECONDS

    finally:
        state["getting_ready"] = False
        hardware.close()


if __name__ == "__main__":
    start_assistant()
