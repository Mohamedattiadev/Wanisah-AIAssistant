# tools/dictation.py
from pynput.keyboard import Controller
import time

def start_dictation(speak, takeCommand, **kwargs):
    """Activates dictation mode to type out spoken text."""
    speak("Dictation mode activated. Please state the text you wish to write.")
    
    # Use the follow-up listener to get the text
    text_to_write = takeCommand()
    
    if text_to_write:
        speak("Typing now, sir.")
        # A small delay to give you time to switch to the correct window
        time.sleep(2) 
        
        keyboard = Controller()
        keyboard.type(text_to_write)
        
        # Confirmation is spoken but not added to the main UI log
        # This is a silent background task now.
    else:
        speak("Dictation cancelled.")
