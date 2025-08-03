# ==============================================================================
# Wanisah AI Assistant - Final Automated Version
# ==============================================================================

# --- Standard Library Imports ---
import os
import sys
import json
import subprocess
import time
import atexit
import socket
import pyaudio
import vosk
import google.generativeai as genai
import requests
from gpt4all import GPT4All
from config.keys import gemini_api_key
from tools import email_service, todo_service, local_commands, weather, calculator
from google.api_core import exceptions

# ==============================================================================
# INITIALIZATION & CONFIGURATION
# ==============================================================================

# --- Configuration ---
PIPER_MODELS = {
    'en': 'en_US-ryan-medium',
    'tr': 'tr_TR-dfki-medium'
}
PIPER_PORTS = {
    'en': 5000,
    'tr': 5001
}

# --- State Management ---
current_lang = 'en'
piper_servers = {} # To hold the server processes

# --- Server Management Functions ---
def wait_for_server(port, timeout=15.0):
    """Waits for a server to become available on a given port."""
    start_time = time.monotonic()
    while True:
        try:
            with socket.create_connection(("localhost", port), timeout=timeout):
                print(f"Server on port {port} is ready.")
                return True
        except (socket.timeout, ConnectionRefusedError):
            if time.monotonic() - start_time >= timeout:
                print(f"Error: Timed out waiting for server on port {port}.")
                return False
            time.sleep(0.5)

def start_piper_servers():
    """Starts a Piper HTTP server for each language and waits for it to be ready."""
    print("Starting Piper TTS servers in the background...")
    for lang, model_name in PIPER_MODELS.items():
        port = PIPER_PORTS[lang]
        command = [
            sys.executable, "-m", "piper.http_server",
            "--model", model_name,
            "--port", str(port)
        ]
        server_process = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        piper_servers[lang] = server_process
        print(f"Launched Piper server for '{lang}' on port {port} (PID: {server_process.pid})")
        
        # Wait for the server to become responsive
        wait_for_server(port)

def shutdown_piper_servers():
    """Shuts down all running Piper server processes."""
    print("\nShutting down Piper TTS servers...")
    for lang, process in piper_servers.items():
        if process.poll() is None:
            print(f"Terminating server for '{lang}' (PID: {process.pid})")
            process.kill()
    print("Shutdown complete.")

atexit.register(shutdown_piper_servers)

# --- Vosk STT Models ---
print("Loading Vosk STT models...")
vosk_models = {
    'en': vosk.Model("models/vosk-model"),
    'tr': vosk.Model("models/vosk-model-tr")
}
mic = pyaudio.PyAudio()
print("Vosk STT models loaded.")

# --- Offline AI Model ---
print("Loading offline AI model...")
offline_model = GPT4All("orca-mini-3b-gguf2-q4_0.gguf", device='cpu')
print("Offline AI model loaded.")

# --- Online AI Model ---
genai.configure(api_key=gemini_api_key)
gemini_model = genai.GenerativeModel('gemini-1.5-flash')
system_prompt = (
    "You are Wanisah, a hyper-efficient and intelligent desktop assistant..." # Your persona prompt here
)
chat_session = gemini_model.start_chat(history=[
    {'role': 'user', 'parts': [system_prompt]},
    {'role': 'model', 'parts': ["Understood. I will be direct and efficient."]}
])


# ==============================================================================
# CORE FUNCTIONS
# ==============================================================================

def speak(text, lang=None):
    """Sends text to the correct local Piper HTTP server and streams the audio."""
    global current_lang
    lang_to_use = lang or current_lang
    port = PIPER_PORTS.get(lang_to_use)

    if not port:
        print(f"Error: No port configured for language '{lang_to_use}'")
        return

    print(f"Wanisah ({lang_to_use}): {text}")
    try:
        url = f"http://localhost:{port}"
        payload = {'text': text}
        player_process = subprocess.Popen(["aplay"], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        with requests.post(url, json=payload, stream=True) as r:
            r.raise_for_status()
            for chunk in r.iter_content(chunk_size=1024):
                if chunk:
                    player_process.stdin.write(chunk)
        
        player_process.stdin.close()
        player_process.wait()

    except requests.exceptions.ConnectionError:
        print(f"Error: Could not connect to the Piper TTS server for '{lang_to_use}' on port {port}.")
    except Exception as e:
        print(f"Error in TTS: {e}")


def takeCommand():
    """Listens for a command using the selected Vosk STT model."""
    global current_lang
    vosk_recognizer = vosk.KaldiRecognizer(vosk_models[current_lang], 16000)
    
    stream = mic.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True, frames_per_buffer=4096)
    print(f"Listening ({current_lang})...")
    stream.start_stream()
    
    try:
        while True:
            data = stream.read(4096, exception_on_overflow=False)
            if vosk_recognizer.AcceptWaveform(data):
                result = json.loads(vosk_recognizer.Result())
                query = result.get("text", "")
                if query:
                    print(f"You: {query}")
                    return query
    except Exception as e:
        print(f"Error during recognition: {e}")
    finally:
        stream.stop_stream()
        stream.close()
    return ""


def chat_online(query):
    # (chat_online function remains the same as before)
    print("Sending to Gemini for a smart response...")
    try:
        response = chat_session.send_message(query)
        speak(response.text.strip())
    except exceptions.ResourceExhausted as e:
        print(f"Gemini quota exceeded: {e}. Falling back to offline model.")
        chat_offline(query)
    except Exception as e:
        print(f"Error communicating with Gemini: {e}")
        speak("I'm sorry, sir. I'm having trouble connecting to the online AI service.")


def chat_offline(query):
    # (chat_offline function remains the same as before)
    prompt = f"User: {query}\nAssistant:"
    print("Generating response from offline model...")
    try:
        response = offline_model.generate(prompt, max_tokens=100)
        speak(response.strip())
    except Exception as e:
        print(f"Error with offline model: {e}")
        speak("I'm sorry, I encountered an error with the local model.")


# ==============================================================================
# MAIN EXECUTION LOOP
# ==============================================================================

if __name__ == '__main__':
    start_piper_servers()
    speak("System online.")
    
    while True:
        main_module = sys.modules[__name__]
        
        query = takeCommand().lower()
        if not query:
            continue

        # --- Router Logic ---
        if local_commands.handle_command(query, speak, main_module):
            continue
        elif "weather in" in query:
            city = query.replace("weather in", "").strip()
            weather.get_weather(city, speak)
        elif "calculate" in query or ("what is" in query and any(c in query for c in "+-*/")):
            result = calculator.calculate(query)
            speak(result)
        elif "send an email" in query:
            email_service.send_email_flow(speak, takeCommand)
        elif "add" in query and "to my to-do list" in query:
            task = query.replace("add", "").replace("to my to-do list", "").strip()
            if task: 
                todo_service.add_todo(task, speak)
        elif "what's on my to-do list" in query or "read my to-do list" in query:
            todo_service.read_todo(speak)
        elif "clear my to-do list" in query:
            todo_service.clear_todo(speak)
        elif "ask the local model" in query or "using offline ai" in query:
            prompt = query.replace("ask the local model", "").replace("using offline ai", "").strip()
            chat_offline(prompt)
        elif "wanisah quit" in query or "exit" in query:
            speak("Goodbye, sir.")
            mic.terminate()
            exit()
        else:
            chat_online(query)
