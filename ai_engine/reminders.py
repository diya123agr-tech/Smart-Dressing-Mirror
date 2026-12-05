import os
import re
import json
import time
import datetime
from google.genai import types
from ai_engine.ai_brain import client, MODELS
from ai_engine.state import state

FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "reminders.json")
_items = []


def _load():
    global _items
    if os.path.exists(FILE):
        try:
            with open(FILE, "r", encoding="utf-8") as f:
                _items = json.load(f)
        except Exception:
            _items = []
    _refresh()


def _save():
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(_items, f, indent=2)
    _refresh()


def _refresh():
    upcoming = sorted([r for r in _items if not r["done"]], key=lambda r: r["due"])
    state["reminders"] = [
        f'{datetime.datetime.strptime(r["due"], "%Y-%m-%d %H:%M:%S").strftime("%d %b, %I:%M %p")}  {r["task"]}'
        for r in upcoming[:5]
    ]


def _ask_gemini(text):
    now = datetime.datetime.now()
    prompt = (
        f"Current date and time: {now:%Y-%m-%d %H:%M}, {now:%A}. "
        f"The user said (may be Hinglish): '{text}'. "
        "Extract the reminder. kal = tomorrow, parso = day after tomorrow, aaj = today. "
        'Reply ONLY JSON: {"task": "short task", "datetime": "YYYY-MM-DD HH:MM"}. '
        'If no time is given, use null for datetime.'
    )
    for model in MODELS:
        try:
            r = client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(response_mime_type="application/json"),
            )
            return json.loads(r.text)
        except Exception as e:
            print(f"[{model}] reminder parse failed: {e}")
    return None


def _parse_offline(text):
    """Gemini ke bina time samjho. Hinglish chalta hai: kal 11 pm meeting, parso subah 9 baje..."""
    t = text.lower().replace("p.m.", "pm").replace("a.m.", "am")
    now = datetime.datetime.now()

    day_word = None
    if re.search(r"\bparso\b|day after tomorrow", t):
        day_word, day = "parso", now.date() + datetime.timedelta(days=2)
    elif re.search(r"\bkal\b|tomorrow", t):
        day_word, day = "kal", now.date() + datetime.timedelta(days=1)
    else:
        day = now.date()

    m = re.search(r"(\d{1,2})(?::(\d{2}))?\s*(am|pm|baje)", t) \
        or re.search(r"(\d{1,2}):(\d{2})()", t) \
        or re.search(r"\bat\s+(\d{1,2})()()", t)
    if not m:
        return None
    hour, minute, mer = int(m.group(1)), int(m.group(2) or 0), m.group(3)
    if hour > 23 or minute > 59:
        return None

    hint_pm = any(w in t for w in ["raat", "night", "evening", "shaam", "afternoon", "dopahar"])
    hint_am = any(w in t for w in ["subah", "morning"])

    if hour <= 12:
        if mer == "pm" or hint_pm:
            hour = hour % 12 + 12
        elif mer == "am" or hint_am:
            hour = hour % 12
        else:
            # am/pm nahi bola: aane wala sabse nazdeek time chuno
            cands = [hour % 12, hour % 12 + 12]
            future = [h for h in cands if datetime.datetime.combine(day, datetime.time(h, minute)) > now]
            if day_word is None and future:
                hour = future[0]
            elif day_word:
                hour = hour % 12 if 5 <= hour <= 11 else hour % 12 + 12
            else:
                hour = cands[0]

    due = datetime.datetime.combine(day, datetime.time(hour, minute))
    if due <= now and day_word is None:
        due += datetime.timedelta(days=1)   # aaj ka time nikal gaya to kal

    if "meeting" in t:
        task = "meeting"
    elif "alarm" in t:
        task = "alarm"
    else:
        task = re.sub(r"\d{1,2}(:\d{2})?\s*(am|pm|baje)?", " ", t)
        task = re.sub(r"\b(remind|me|to|at|on|set|a|an|the|reminder|kal|parso|aaj|tomorrow|today|"
                      r"yaad|dilana|dilao|hai|ko|subah|shaam|raat|morning|evening|night|please)\b", " ", task)
        task = " ".join(task.split()) or "reminder"
    return {"task": task, "datetime": due.strftime("%Y-%m-%d %H:%M")}


def add_reminder(text):
    data = _parse_offline(text)          # pehle khud samjho (Gemini ki zaroorat nahi)
    if not data:
        data = _ask_gemini(text)         # na samjhe to Gemini se
    if not data or not data.get("datetime"):
        return "Sorry, I could not understand the time. Please say it with the time, for example remind me tomorrow meeting at 11 pm."
    try:
        due = datetime.datetime.strptime(data["datetime"], "%Y-%m-%d %H:%M")
    except Exception:
        return "Sorry, I could not understand the time."
    if due <= datetime.datetime.now():
        return "That time has already passed."
    task = data.get("task") or "Reminder"
    _items.append({"task": task, "due": due.strftime("%Y-%m-%d %H:%M:%S"), "done": False})
    _save()
    return f"Okay, I will remind you about {task} on {due.strftime('%A at %I:%M %p')}."


NUM_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
             "seven": 7, "eight": 8, "nine": 9, "ten": 10}


def add_timer(text):
    t = text.lower()
    for w, n in NUM_WORDS.items():
        t = re.sub(r"\b" + w + r"\b", str(n), t)
    m = re.search(r"(\d+)\s*(second|sec|minute|min|hour|hr)?", t)
    if not m:
        return "Please say how long, for example timer 5 minutes."
    n = int(m.group(1))
    unit = m.group(2) or "minute"          # unit na bola to minute maan lo
    if unit in ("hour", "hr"):
        seconds, label = n * 3600, "hour"
    elif unit.startswith("min"):
        seconds, label = n * 60, "minute"
    else:
        seconds, label = n, "second"
    due = datetime.datetime.now() + datetime.timedelta(seconds=seconds)
    _items.append({"task": "Timer finished", "due": due.strftime("%Y-%m-%d %H:%M:%S"), "done": False})
    _save()
    return f"Timer set for {n} {label}{'s' if n != 1 else ''}."


def list_text():
    if not state["reminders"]:
        return "You have no reminders."
    return "You have " + str(len(state["reminders"])) + " reminders. First one: " + state["reminders"][0]


def check_due():
    """Main loop se bulao. Jo time ho chuka unki list wapas karta hai."""
    now = datetime.datetime.now()
    fired = []
    for r in _items:
        if not r["done"] and datetime.datetime.strptime(r["due"], "%Y-%m-%d %H:%M:%S") <= now:
            r["done"] = True
            fired.append(r["task"])
    if fired:
        state["alert"] = " | ".join(fired)
        state["alert_until"] = time.time() + 60
        _save()
    if state["alert"] and time.time() > state["alert_until"]:
        state["alert"] = ""
    return fired


_load()
