# tools/local_commands.py
import webbrowser
import subprocess
import datetime
from . import system_info 

# --- USER CONFIGURATION ---
# Change these to your preferred applications
FILE_MANAGER = "pcmanfm" # E.g., "dolphin", "pcmanfm", "thunar"
TERMINAL = "alacritty"       # E.g., "alacritty", "gnome-terminal"
SCREENSHOT_TOOL = "scrot" # E.g., "flameshot gui"

# --- COMMAND FUNCTIONS ---

def open_rofi(speak, **kwargs):
    speak("As you wish.")
    subprocess.run(["rofi", "-show", "drun"])

def open_terminal(speak, **kwargs):
    speak("Opening terminal.")
    subprocess.run([TERMINAL])

def open_file_manager(speak, **kwargs):
    speak("Opening the file manager.")
    try:
        subprocess.run([FILE_MANAGER])
    except FileNotFoundError:
        speak(f"I'm sorry, sir, I could not find the file manager named '{FILE_MANAGER}'. Please check the configuration in the local_commands file.")

def take_screenshot(speak, **kwargs):
    speak("Taking a screenshot.")
    subprocess.run(SCREENSHOT_TOOL.split()) # .split() helps with commands that have arguments

# ... (rest of the functions from the previous version remain the same) ...
def switch_workspace(query, speak, **kwargs):
    workspace = ''.join(filter(str.isdigit, query))
    if workspace:
        speak(f"Switching to workspace {workspace}.")
        subprocess.run(["qtile", "cmd-obj", "-o", "group", "-i", workspace, "-f", "toscreen"])
    else:
        speak("You need to specify a workspace number.")

def update_system(speak, **kwargs):
    speak("Checking for system updates, sir. This may require your password.")
    subprocess.Popen([TERMINAL, "yay", "-Syu"])

def get_time(speak, **kwargs):
    speak(f"Sir, the time is {datetime.datetime.now().strftime('%I:%M %p')}.")

def get_cpu_usage(speak, **kwargs):
    speak(system_info.get_cpu_usage())

def get_memory_usage(speak, **kwargs):
    speak(system_info.get_memory_usage())
