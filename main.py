# ==============================================================================
# Wanisah AI Assistant - Final Version with Custom UI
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
import queue
import threading
from pynput import keyboard
from config.keys import gemini_api_key
from config.persona import persona_prompt
from tools import command_hub
from tools.startup import UIManager # Import your UI class
from google.api_core import exceptions

# ==============================================================================
# UI & LOGGING
# ==============================================================================
ui = UIManager()

# ==============================================================================
# INITIALIZATION & CONFIGURATION
# ==============================================================================

# --- Configuration ---
PIPER_MODELS = {'en': 'en_US-ryan-medium', 'tr': 'tr_TR-dfki-medium'}
PIPER_PORTS = {'en': 5000, 'tr': 5001}
PUSH_TO_TALK_KEY = keyboard.Key.ctrl_r

FLASH_MODELS = [
    'gemini-2.5-flash',
    'gemini-2.5-flash-lite',
    'gemini-1.5-flash',
    'gemini-1.5-flash-lite',
    'gemini-1.0-flash-lite',
    'gemini-1.5-flash-latest'  # Optional alias or for compatibility
]

PRO_MODELS = [
    'gemini-1.5-pro',
    'gemini-1.0-pro',
    'gemini-1.5-pro-latest'  # Optional alias or for compatibility
]


# --- State Management ---
current_lang = 'en'
piper_servers = {}
command_queue = queue.Queue()
is_ptt_pressed = threading.Event()
speaking_process = None
last_query = ""
last_spoken_text = ""
current_flash_index = 0
current_pro_index = 0
gemini_model = None
chat_session = None

# --- Server Management ---
def wait_for_server(port, timeout=15.0):
    start_time = time.monotonic()
    while True:
        try:
            with socket.create_connection(("localhost", port), timeout=1.0):
                ui.log(f"Server on port {port} is ready.", level='success')
                return True
        except (socket.timeout, ConnectionRefusedError):
            if time.monotonic() - start_time >= timeout:
                ui.log(f"Timed out waiting for server on port {port}.", level='error')
                return False
            time.sleep(0.5)

def start_piper_servers():
    ui.log("Starting Piper TTS servers...", level='info')
    for lang, model_name in PIPER_MODELS.items():
        port = PIPER_PORTS[lang]
        command = [sys.executable, "-m", "piper.http_server", "--model", model_name, "--port", str(port)]
        server_process = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        piper_servers[lang] = server_process
        ui.log(f"Launched Piper server for '{lang}' on port {port} (PID: {server_process.pid})", level='info')
        wait_for_server(port)

def shutdown_piper_servers():
    # Standard print is fine here as the UI is not active during shutdown
    print("\nShutting down Piper TTS servers...")
    for lang, process in piper_servers.items():
        if process and process.poll() is None:
            print(f"Terminating server for '{lang}' (PID: {process.pid})")
            process.kill()
    print("Shutdown complete.")
atexit.register(shutdown_piper_servers)


# --- STT and AI Model Initialization ---
ui.log("Loading Vosk STT models...", level='info')
vosk_models = {'en': vosk.Model("models/vosk-model"), 'tr': vosk.Model("models/vosk-model-tr")}
mic = pyaudio.PyAudio()
ui.log("Vosk STT models loaded.", level='success')

def initialize_gemini(model_type='flash'):
    """Initializes or switches the Gemini model and chat session."""
    global gemini_model, chat_session, current_flash_index, current_pro_index
    
    model_list = FLASH_MODELS if model_type == 'flash' else PRO_MODELS
    current_index = current_flash_index if model_type == 'flash' else current_pro_index

    if current_index >= len(model_list):
        ui.log(f"All {model_type} models have exhausted their quotas.", level='error')
        return False

    model_name = model_list[current_index]
    ui.log(f"Initializing Gemini with {model_type} model: {model_name}", level='info')
    
    genai.configure(api_key=gemini_api_key)
    gemini_model = genai.GenerativeModel(model_name)
    chat_session = gemini_model.start_chat(history=[{'role': 'user', 'parts': [persona_prompt]}, {'role': 'model', 'parts': ["Understood."]}])
    ui.log("Gemini AI initialized.", level='success')
    return True

# ==============================================================================
# CORE FUNCTIONS
# ==============================================================================

def speak(text, lang=None):
    """Speaks text using a non-blocking background process."""
    global current_lang, speaking_process, last_spoken_text
    lang_to_use = lang or current_lang
    port = PIPER_PORTS.get(lang_to_use)
    if not port or lang_to_use not in piper_servers:
        return

    if speaking_process and speaking_process.poll() is None:
        speaking_process.kill()

    last_spoken_text = text
    ui.show_ai_response(text)  # <- This shows the response in the separate UI area

    try:
        url = f"http://localhost:{port}"
        payload = {'text': text}
        speaking_process = subprocess.Popen(["aplay"], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with requests.post(url, json=payload, stream=True) as r:
            r.raise_for_status()
            for chunk in r.iter_content(chunk_size=1024):
                if chunk:
                    speaking_process.stdin.write(chunk)
        speaking_process.stdin.close()
    except Exception as e:
        ui.log(f"Error in TTS: {e}", level='error')

def takeCommand():
    """A utility function for tools like 'send_email' to ask follow-up questions."""
    global current_lang
    vosk_recognizer = vosk.KaldiRecognizer(vosk_models[current_lang], 16000)
    stream = mic.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True, frames_per_buffer=4096)
    ui.set_status(f"Listening for follow-up ({current_lang})...")
    stream.start_stream()
    try:
        while True:
            data = stream.read(4096, exception_on_overflow=False)
            if vosk_recognizer.AcceptWaveform(data):
                result = json.loads(vosk_recognizer.Result())
                query = result.get("text", "")
                if query:
                    ui.log(f"You (follow-up): {query}", level='info')
                    return query
    except Exception as e:
        ui.log(f"Error during follow-up recognition: {e}", level='error')
    finally:
        stream.stop_stream()
        stream.close()
    return ""

def chat(query, model_type='flash'):
    """Handles conversational chat, automatically switching models on failure."""
    global current_flash_index, current_pro_index, last_query
    
    if not gemini_model or (model_type == 'flash' and gemini_model.model_name not in FLASH_MODELS) or \
       (model_type == 'pro' and gemini_model.model_name not in PRO_MODELS):
        if not initialize_gemini(model_type):
            speak("I'm sorry, sir, all online models for this task are currently unavailable.")
            return

    model_list = FLASH_MODELS if model_type == 'flash' else PRO_MODELS
    current_index = current_flash_index if model_type == 'flash' else current_pro_index
    
    ui.set_status(f"Sending to Gemini ({model_list[current_index]})...")
    try:
        response = chat_session.send_message(query)
        ui.show_ai_response(response.text.strip())  # <== ADD THIS
        speak(response.text.strip())
    except exceptions.ResourceExhausted:
        ui.log(f"Quota for {model_list[current_index]} exhausted.", level='warning')
        if model_type == 'flash': current_flash_index += 1
        else: current_pro_index += 1
        speak("Primary model quota reached. Attempting to switch to backup model, sir.")
        chat(last_query, model_type)
    except Exception:
        speak("I'm sorry, sir. I'm having trouble connecting to the online AI service.")

def keyboard_listener_thread():
    """Listens for keyboard events and sets the PTT flag."""
    def on_press(key):
        global speaking_process
        if key == PUSH_TO_TALK_KEY:
            if speaking_process and speaking_process.poll() is None:
                ui.set_status("--- Interruption Detected! ---")
                speaking_process.kill()
                speaking_process = None
            is_ptt_pressed.set()

    def on_release(key):
        if key == PUSH_TO_TALK_KEY:
            is_ptt_pressed.clear()

    with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
        listener.join()

# ==============================================================================
# MAIN EXECUTION LOOP
# ==============================================================================

if __name__ == '__main__':
    start_piper_servers()
    initialize_gemini()

    k_thread = threading.Thread(target=keyboard_listener_thread, daemon=True)
    k_thread.start()

    ui.set_status("Wanisah is ready. Press and HOLD Right CTRL to speak.")
    
    speak("System online.")
    
    is_recording = False
    
    while True:
        if is_ptt_pressed.is_set():
            if not is_recording:
                is_recording = True
                frames = []
                stream = mic.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True, frames_per_buffer=4096)
                ui.set_status(f"Listening ({current_lang})...")
                stream.start_stream()

            data = stream.read(4096, exception_on_overflow=False)
            frames.append(data)
        
        elif not is_ptt_pressed.is_set() and is_recording:
            is_recording = False
            stream.stop_stream()
            stream.close()
            ui.set_status("Recognizing...")

            vosk_recognizer = vosk.KaldiRecognizer(vosk_models[current_lang], 16000)
            vosk_recognizer.AcceptWaveform(b''.join(frames))
            result = json.loads(vosk_recognizer.FinalResult())
            query = result.get("text", "").lower()
            
            if not query:
                ui.set_status("Wanisah is ready. Press and HOLD Right CTRL to speak.")
                continue
            
            ui.show_user_input(query)
            last_query = query
            
            if "wanisah quit" in query or "exit" in query:
                speak("Goodbye, sir.")
                mic.terminate()
                exit()
            
            if "continue" in query:
                 if 'last_spoken_text' in globals() and last_spoken_text: speak(last_spoken_text)
                 else: speak("There is nothing to continue, sir.")
                 continue

            pro_triggers = ["analyze", "think about", "in detail", "give me a detailed answer", "explain deeply"]
            
            use_pro = False
            for trigger in pro_triggers:
                if query.startswith(trigger):
                    use_pro = True
                    query = query.replace(trigger, "").strip()
                    break
            
            if use_pro:
                speak("Thinking, sir.")
                chat(query, model_type='pro')
                continue

            handled = command_hub.route_command(
                query=query, 
                speak=speak, 
                takeCommand=takeCommand,
                main_module=sys.modules[__name__]
            )
            
            if not handled:
                chat(query, model_type='flash')
            
            # After command, reset status
            ui.set_status("Wanisah is ready. Press and HOLD Right CTRL to speak.")

        time.sleep(0.05)
