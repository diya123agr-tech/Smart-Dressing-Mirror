
import logging
import threading

from flask import Flask, jsonify
from ai_engine.state import state

app = Flask(__name__)
logging.getLogger("werkzeug").setLevel(logging.ERROR)

HTML = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Smart Dressing Mirror</title>

<style>
* {
    box-sizing: border-box;
}

body {
    background: #000;
    color: #fff;
    font-family: Segoe UI, Arial, sans-serif;
    margin: 0;
    min-height: 100vh;
    overflow: hidden;
    transition: opacity .4s;
}

#ui {
    padding: 35px;
    display: flex;
    flex-direction: column;
    min-height: 100vh;
}

#clock {
    font-size: clamp(55px, 10vw, 110px);
    font-weight: 200;
}

#date {
    font-size: 25px;
    color: #aaa;
    margin-bottom: 25px;
}

.chip {
    display: inline-block;
    border: 1px solid #666;
    border-radius: 30px;
    padding: 8px 18px;
    margin: 0 8px 10px 0;
    font-size: 20px;
}

.on {
    border-color: #fff;
}

.section {
    margin-top: 25px;
    font-size: 23px;
}

.label {
    color: #888;
    font-size: 17px;
    letter-spacing: 2px;
}

#readyTimer {
    margin-top: 25px;
    font-size: 25px;
    color: #ddd;
}

#elapsed {
    font-size: 48px;
    font-weight: 300;
    margin-top: 8px;
}

#alert {
    background: #fff;
    color: #000;
    font-size: 28px;
    padding: 18px 25px;
    border-radius: 12px;
    margin-top: 20px;
    display: none;
}

#bottom {
    margin-top: auto;
    color: #888;
    font-size: 18px;
}
</style>
</head>

<body>
<div id="ui">

    <div id="clock"></div>
    <div id="date"></div>

    <div>
        <span class="chip" id="light"></span>
        <span class="chip" id="music"></span>
        <span class="chip" id="bt"></span>
    </div>

    <div id="readyTimer">
        <div class="label">GETTING READY TIMER</div>
        <div id="elapsed">00:00</div>
        <div id="timerStatus">Timer not started</div>
    </div>

    <div id="alert"></div>

    <div class="section">
        <div class="label">REMINDERS</div>
        <div id="rem"></div>
    </div>

    <div id="bottom">
        <div id="heard"></div>
        <div id="reply"></div>
    </div>

</div>

<script>
const clock = document.getElementById("clock");
const date = document.getElementById("date");
const ui = document.getElementById("ui");
const alertBox = document.getElementById("alert");

function tick() {
    const d = new Date();

    clock.textContent = d.toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit"
    });

    date.textContent = d.toLocaleDateString([], {
        weekday: "long",
        day: "numeric",
        month: "long"
    });
}

function formatTime(seconds) {
    const minutes = Math.floor(seconds / 60);
    const remaining = seconds % 60;

    return String(minutes).padStart(2, "0") +
        ":" +
        String(remaining).padStart(2, "0");
}

async function refresh() {
    try {
        const response = await fetch("/state");
        const s = await response.json();

        ui.style.display = s.mirror ? "flex" : "none";

        document.body.style.opacity =
            0.2 + 0.8 * s.brightness / 100;

        const light = document.getElementById("light");
        light.textContent = "Light " + (s.light ? "ON" : "OFF");
        light.className = "chip" + (s.light ? " on" : "");

        const music = document.getElementById("music");
        music.textContent = s.music
            ? "Playing: " + s.music
            : "Music OFF";
        music.className = "chip" + (s.music ? " on" : "");

        const bt = document.getElementById("bt");
        bt.textContent = "Bluetooth " + (s.bluetooth ? "ON" : "OFF");
        bt.className = "chip" + (s.bluetooth ? " on" : "");

        document.getElementById("rem").innerHTML =
            s.reminders.length
                ? s.reminders.map(x => {
                    const line = document.createElement("div");
                    line.textContent = x;
                    return line.outerHTML;
                }).join("")
                : "None";

        document.getElementById("heard").textContent =
            s.last_heard ? "You: " + s.last_heard : "";

        document.getElementById("reply").textContent =
            s.last_reply ? "Mirror: " + s.last_reply : "";

        const elapsed = document.getElementById("elapsed");
        const status = document.getElementById("timerStatus");

        elapsed.textContent = formatTime(
            Number(s.getting_ready_elapsed || 0)
        );

        status.textContent = s.getting_ready
            ? "Getting ready..."
            : "Timer not started";

        alertBox.style.display = s.alert ? "block" : "none";
        alertBox.textContent = s.alert || "";

    } catch (error) {
        console.log("UI refresh error:", error);
    }
}

tick();
refresh();

setInterval(tick, 1000);
setInterval(refresh, 500);
</script>

</body>
</html>
"""


@app.route("/")
def index():
    return HTML


@app.route("/state")
def get_state():
    return jsonify(state)


def start_ui():
    def run_server():
        app.run(
            host="0.0.0.0",
            port=5000,
            debug=False,
            use_reloader=False
        )

    threading.Thread(
        target=run_server,
        daemon=True
    ).start()

    print("Mirror UI: http://localhost:5000")
