# tools/web_commands.py
import webbrowser

def open_youtube(speak, **kwargs):
    speak("Opening YouTube, sir.")
    webbrowser.open("https://www.youtube.com/")

def open_google(speak, **kwargs):
    speak("Opening Google.")
    webbrowser.open("https://www.google.com")

def search_google(query, speak, **kwargs):
    search_term = ""
    if "search for" in query:
        search_term = query.split("search for", 1)[1].strip()
    elif "look up" in query:
        search_term = query.split("look up", 1)[1].strip()

    if search_term:
        speak(f"Searching the web for {search_term}.")
        webbrowser.open(f"https://www.google.com/search?q={search_term}")
    else:
        speak("I am sorry, I didn't catch what you wanted to search for.")
