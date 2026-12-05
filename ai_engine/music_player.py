import os
import random
import pygame
from ai_engine.state import state

MUSIC_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "music")
NORMAL_VOL = 0.5
DUCK_VOL = 0.1

pygame.mixer.init()
_songs = []
_current = None


def _load_songs():
    global _songs
    if os.path.isdir(MUSIC_DIR):
        _songs = [f for f in os.listdir(MUSIC_DIR) if f.lower().endswith(".mp3")]
    else:
        _songs = []
    return _songs


def _play(song):
    global _current
    pygame.mixer.music.load(os.path.join(MUSIC_DIR, song))
    pygame.mixer.music.set_volume(NORMAL_VOL)
    pygame.mixer.music.play()
    _current = song
    state["music"] = os.path.splitext(song)[0]
    print("Playing:", song)


def play_music():
    if not _load_songs():
        return False
    _play(random.choice(_songs))
    return True


def next_music():
    if not _load_songs():
        return False
    choices = [s for s in _songs if s != _current] or _songs
    _play(random.choice(choices))
    return True


def stop_music():
    pygame.mixer.music.stop()
    state["music"] = None


def duck():
    pygame.mixer.music.set_volume(DUCK_VOL)


def unduck():
    pygame.mixer.music.set_volume(NORMAL_VOL)


def tick():
    """Gaana khatam ho jaye to agla chala do. Main loop se bulao."""
    if state["music"] and not pygame.mixer.music.get_busy():
        next_music()
