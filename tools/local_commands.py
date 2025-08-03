import webbrowser
import subprocess
import datetime
from . import system_info 

def handle_command(query, speak, main_module):
    """
    Checks for and executes local desktop commands.
    Returns True if a command was handled, False otherwise.
    """
    # --- Language Switching ---
    if "switch to turkish" in query:
        main_module.current_lang = 'tr'
        speak("Tamam, Türkçe'ye geçiyorum.", lang='tr') # Speak confirmation in Turkish
        return True
    elif "switch to english" in query:
        main_module.current_lang = 'en'
        speak("Okay, switching to English.", lang='en') # Speak confirmation in English
        return True

    # --- Web Commands ---
    if "open youtube" in query:
        speak("Opening YouTube, sir.")
        webbrowser.open("https://www.youtube.com/")
        return True
    
    # --- Other Commands ---
    # (Add your other elif blocks for rofi, time, system_info, etc. here)
    elif 'open rofi' in query:
        speak("As you wish.")
        subprocess.run(["rofi", "-show", "drun"])
        return True
    elif "the time" in query:
        strfTime = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"Sir, the time is {strfTime}")
        return True
    elif "cpu usage" in query:
        speak(system_info.get_cpu_usage())
        return True
    elif "memory usage" in query:
        speak(system_info.get_memory_usage())
        return True
        
    return False
