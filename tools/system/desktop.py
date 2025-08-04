# tools/system/desktop.py
import subprocess
import datetime
import pyperclip
from tools import Command # Import the master Command class
from . import info as system_info # Use a relative import for the info tool

# --- USER CONFIGURATION ---
# You can easily change your preferred applications here
FILE_MANAGER = "pcmanfm" # E.g., "dolphin", "pcmanfm", "thunar"
TERMINAL = "kitty"       # E.g., "alacritty", "gnome-terminal"

# ==============================================================================
# ACTION FUNCTIONS
# ==============================================================================

def open_rofi(speak, **kwargs):
    """Launches the Rofi application launcher."""
    speak("As you wish.")
    subprocess.run(["rofi", "-show", "drun"])

def open_terminal(speak, **kwargs):
    """Opens your preferred terminal emulator."""
    speak("Opening terminal.")
    subprocess.run([TERMINAL])

def open_file_manager(speak, **kwargs):
    """Opens your preferred file manager."""
    speak("Opening the file manager.")
    try:
        subprocess.run([FILE_MANAGER])
    except FileNotFoundError:
        speak(f"I'm sorry, sir, I could not find the file manager named '{FILE_MANAGER}'.")

def switch_workspace(query, speak, **kwargs):
    """Switches to a specified Qtile workspace."""
    workspace = ''.join(filter(str.isdigit, query))
    if workspace:
        speak(f"Switching to workspace {workspace}.")
        subprocess.run(["qtile", "cmd-obj", "-o", "group", "-i", workspace, "-f", "toscreen"])
    else:
        speak("You need to specify a workspace number.")

def get_time(speak, **kwargs):
    """Speaks the current time."""
    speak(f"Sir, the time is {datetime.datetime.now().strftime('%I:%M %p')}.")

def get_cpu_usage(speak, **kwargs):
    """Speaks the current CPU usage."""
    speak(system_info.get_cpu_usage())

def get_memory_usage(speak, **kwargs):
    """Speaks the current memory usage."""
    speak(system_info.get_memory_usage())

def yank_last_response(speak, last_spoken_text, **kwargs):
    """Copies the last spoken response from the assistant to the clipboard."""
    if last_spoken_text:
        pyperclip.copy(last_spoken_text)
        speak("Yanked.")
    else:
        speak("There is nothing to yank, sir.")


# ==============================================================================
# COMMAND REGISTRATION
# ==============================================================================

# This list registers every function in this file as a command that the
# central command_hub can understand and execute.
COMMANDS = [
    Command(open_rofi),
    Command(open_terminal),
    Command(open_file_manager),
    Command(switch_workspace, requires_query=True),
    Command(get_time),
    Command(get_cpu_usage),
    Command(get_memory_usage),
    Command(yank_last_response, requires_last_spoken_text=True),
]
