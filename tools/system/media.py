# tools/multimedia.py
import subprocess

def increase_volume(speak, **kwargs):
    speak("Increasing volume.")
    # Uses pactl to increase volume for the default sink by 5%
    subprocess.run(["pactl", "set-sink-volume", "@DEFAULT_SINK@", "+5%"])

def decrease_volume(speak, **kwargs):
    speak("Decreasing volume.")
    subprocess.run(["pactl", "set-sink-volume", "@DEFAULT_SINK@", "-5%"])

def mute_volume(speak, **kwargs):
    speak("Muting audio.")
    subprocess.run(["pactl", "set-sink-mute", "@DEFAULT_SINK@", "toggle"])
