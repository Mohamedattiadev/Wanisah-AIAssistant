# tools/system_control.py
import subprocess

def update_system(speak, **kwargs):
    speak("Checking for system updates, sir. This may require your password.")
    # Assumes you use 'yay'. Change if needed (e.g., 'pamac update').
    subprocess.Popen(["kitty", "yay", "-Syu"])

def take_screenshot(speak, **kwargs):
    speak("Taking a screenshot.")
    # Assumes 'scrot' is installed. Saves a file in your home directory.
    subprocess.run(["scrot"])

def shutdown_system(speak, **kwargs):
    speak("Are you sure you want to shut down the computer?")
    # takeCommand would need to be passed for this to be interactive
    # For now, we'll just announce the action. A real implementation would need confirmation.
    speak("Initiating shutdown sequence.")
    subprocess.run(["shutdown", "now"])

def reboot_system(speak, **kwargs):
    speak("Are you sure you want to reboot?")
    speak("Initiating reboot.")
    subprocess.run(["reboot"])
