# tools/system/system.py
import os
import subprocess
from datetime import datetime
from tools import Command


# --- Action Functions ---
def update_system(speak, **kwargs):
    speak("Checking for system updates, sir. This may require your password.")
    # Assumes 'kitty' terminal and 'yay' helper. Change if needed.
    subprocess.Popen(["alacritty", "-e", "yay", "-Syu"])

def take_screenshot(speak, **kwargs):
    speak("Taking a screenshot.")
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    output_dir = os.path.expanduser("~/Screenshots")
    os.makedirs(output_dir, exist_ok=True)
    filename = os.path.join(output_dir, f"maim-full-{timestamp}.png")

    # Save screenshot to file
    subprocess.run(["maim", filename])

    # Also copy screenshot to clipboard using xclip
    subprocess.run(["maim", "-o"], stdout=subprocess.PIPE)  # make sure -o disables double capture
    subprocess.run(["maim", "-o"], stdout=subprocess.PIPE)
    with open(filename, "rb") as f:
        subprocess.run(["xclip", "-selection", "clipboard", "-t", "image/png"], stdin=f)


def shutdown_system(speak, takeCommand, **kwargs):
    speak("Are you sure you want to shut down the computer, sir?")
    confirmation = takeCommand()
    if confirmation and "yes" in confirmation.lower():
        speak("Shutting down now. Goodbye, sir.")
        subprocess.run(["shutdown", "now"])
    else:
        speak("Shutdown cancelled.")

def reboot_system(speak, takeCommand, **kwargs):
    speak("Are you sure you want to reboot, sir?")
    confirmation = takeCommand()
    if confirmation and "yes" in confirmation.lower():
        speak("Rebooting now.")
        subprocess.run(["reboot"])
    else:
        speak("Reboot cancelled.")

def lock_screen(speak, **kwargs):
    speak("Locking the screen.")
    # Uses loginctl, which is standard on systemd systems like Arch
    subprocess.run(["betterlockscreen", "-l"])

# --- Command Registration ---
COMMANDS = [
    Command(update_system),
    Command(take_screenshot),
    Command(shutdown_system, requires_takeCommand=True),
    Command(reboot_system, requires_takeCommand=True),
    Command(lock_screen),
]
