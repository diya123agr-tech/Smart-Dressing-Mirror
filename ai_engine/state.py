
# Shared state: poore project ki common state

state = {
    "light": False,
    "mirror": True,
    "bluetooth": False,
    "brightness": 100,
    "music": None,
    "last_heard": "",
    "last_reply": "",
    "reminders": [],
    "alert": "",
    "alert_until": 0,

    # Automatic getting-ready timer
    "getting_ready": False,
    "getting_ready_start": 0.0,
    "getting_ready_elapsed": 0,
    "getting_ready_next_alert": 60,
}
