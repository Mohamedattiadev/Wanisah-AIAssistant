# ==============================================================================
# Wanisah AI Assistant - Final Version with Custom UI and New Tools
# ==============================================================================
import os, sys, json, subprocess, time, atexit, socket, pyaudio, vosk, google.generativeai as genai, requests, queue, threading, pyperclip
from pynput import keyboard
from config.keys import gemini_api_key
from config.persona import persona_prompt
from tools import command_hub, router # Import the new router
from tools.startup import UIManager
from google.api_core import exceptions
from tools.genAi_models import FLASH_MODELS, PRO_MODELS
# --- UI & LOGGING ---
ui = UIManager()

# --- INITIALIZATION & CONFIGURATION ---
PIPER_MODELS = {'en': 'en_US-ryan-medium', 'tr': 'tr_TR-dfki-medium'}
PIPER_PORTS = {'en': 5000, 'tr': 5001}
# PUSH_TO_TALK_KEY = keyboard.Key.ctrl_r
PUSH_TO_TALK_KEY = keyboard.Key.alt_l


# --- State Management ---
input_queue = queue.Queue()
prompt_active = threading.Event() # To signal when the text prompt is active
current_lang = 'en'
piper_servers = {}
command_queue = queue.Queue()
is_ptt_pressed = threading.Event()
speaking_process = None
last_query = ""
last_spoken_text = ""
current_flash_index, current_pro_index = 0, 0
gemini_model, chat_session = None, None
mode = 'voice'

# --- Server Management ---
# (start_piper_servers, shutdown_piper_servers, wait_for_server functions remain the same)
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
        ui.log(f"Launched Piper server for '{lang}' on port {port}", level='info')
        wait_for_server(port)

def shutdown_piper_servers():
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
    # (initialize_gemini function remains the same)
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

# --- Core Functions ---
def speak(text, lang=None):
    # (speak function remains the same)
    global current_lang, speaking_process, last_spoken_text
    lang_to_use = lang or current_lang
    port = PIPER_PORTS.get(lang_to_use)
    if not port or lang_to_use not in piper_servers: return
    if speaking_process and speaking_process.poll() is None: speaking_process.kill()
    last_spoken_text = text
    ui.show_ai_response(text)
    try:
        url = f"http://localhost:{port}"
        payload = {'text': text}
        speaking_process = subprocess.Popen(["aplay"], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with requests.post(url, json=payload, stream=True) as r:
            r.raise_for_status()
            for chunk in r.iter_content(chunk_size=1024):
                if chunk: speaking_process.stdin.write(chunk)
        speaking_process.stdin.close()
    except Exception as e:
        ui.log(f"Error in TTS: {e}", level='error')

def takeCommand():
    # (takeCommand utility function remains the same)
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
                    ui.log(query, speaker='user')
                    return query
    except Exception as e:
        ui.log(f"Error during follow-up recognition: {e}", level='error')
    finally:
        stream.stop_stream()
        stream.close()
    return ""

def chat(query, model_type='flash'):
    # (chat function remains the same)
    global current_flash_index, current_pro_index, last_query
    if not gemini_model or (model_type == 'flash' and gemini_model.model_name not in FLASH_MODELS) or \
       (model_type == 'pro' and gemini_model.model_name not in PRO_MODELS):
        if not initialize_gemini(model_type):
            speak("I'm sorry, sir, all online models are unavailable.")
            return
    model_list = FLASH_MODELS if model_type == 'flash' else PRO_MODELS
    current_index = current_flash_index if model_type == 'flash' else current_pro_index
    ui.set_status(f"Sending to Gemini ({model_list[current_index]})...")
    try:
        response = chat_session.send_message(query)
        speak(response.text.strip())
    except exceptions.ResourceExhausted:
        ui.log(f"Quota for {model_list[current_index]} exhausted.", level='warning')
        if model_type == 'flash': current_flash_index += 1
        else: current_pro_index += 1
        speak("Primary model quota reached. Switching to backup model.")
        chat(last_query, model_type)
    except Exception:
        speak("I'm sorry, sir, I'm having trouble connecting to the online AI service.")


def toggle_mode():
    """Toggles between 'voice' and 'text' input modes cleanly."""
    global mode
    was_text_mode = (mode == 'text')
    
    mode = 'text' if mode == 'voice' else 'voice'
    status = f"Switched to {mode.upper()} mode."
    ui.set_status(status)
    speak(status)

    if mode == 'voice' and was_text_mode:
        # We are switching AWAY from text mode.
        # Signal the input thread to stop showing a prompt.
        prompt_active.clear()
        # The main loop will handle clearing any visible ">>" prompt.
        # This small write helps interrupt the blocking readline in the input thread.
        sys.stdout.write('\n')
        sys.stdout.flush()
    elif mode == 'text':
        # We are switching INTO text mode.
        # Signal the input thread to show a prompt.
        prompt_active.set()

def threaded_input_collector():
    """
    Runs in a daemon thread to collect user input without blocking the main loop.
    Communicates with the main thread via the input_queue.
    """
    while True:
        # The prompt_active event controls when this thread tries to get input.
        prompt_active.wait() # This will block until mode is switched to 'text'
        try:
            # Once unblocked, get input. This line will now block this background
            # thread, but NOT the main application.
            command = sys.stdin.readline().strip()
            if command:
                input_queue.put(command)
        except Exception:
            # If any error occurs, just continue the loop
            continue


def keyboard_listener_thread():
    """Listens for global hotkeys in a separate thread."""
    key_buffer = []
    pressed_keys = set()

    def on_press(key):
        nonlocal key_buffer
        global speaking_process, last_spoken_text

        pressed_keys.add(key)

        # --- PTT & Interrupt ---
        if key == PUSH_TO_TALK_KEY:
            is_ptt_pressed.set()
            if speaking_process and speaking_process.poll() is None:
                ui.set_status("--- Interruption Detected! ---")
                speaking_process.kill()
                speaking_process = None
            key_buffer = []  # Reset buffer on new PTT press

        # --- Hotkey Combinations (only when PTT key is held) ---
        if PUSH_TO_TALK_KEY in pressed_keys:
            key_char = ''
            try:
                key_char = key.char
            except AttributeError:
                pass  # It's a special key, not a character key

            # Hotkey: Toggle Mode (Ctrl+m)
            if key_char == 'm':
                toggle_mode()
                key_buffer = [] # Reset buffer to prevent accidental commands like 'yd'
                return # Action handled, no need to process further

            # Hotkey: Yank last response to clipboard (Ctrl+Y+Y)
            if key_char == 'y':
                key_buffer.append('y')
                if len(key_buffer) > 2: key_buffer.pop(0) # Keep buffer size at 2

                if key_buffer == ['y']:
                    if last_spoken_text:
                        pyperclip.copy(last_spoken_text)
                        ui.log("Last response yanked to clipboard.", level='success')
                    else:
                        ui.log("No response to yank.", level='warning')
                    key_buffer = []  # Reset buffer after successful action

    def on_release(key):
        if key == PUSH_TO_TALK_KEY:
            is_ptt_pressed.clear()

        try:
            pressed_keys.remove(key)
        except KeyError:
            pass # Key was already removed or not in set

    with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
        listener.join()


# A helper function to bridge the keyword router with the new command hub
def find_intent_from_query(query):
    # This is a simplified version of the old keyword router.
    # It maps keywords to the function names (intents) expected by the command hub.
    if "weather in" in query: return "get_weather"
    if "calculate" in query or ("what is" in query and any(c in query for c in "+-*/")): return "calculate"
    if "send an email" in query: return "send_email"
    if "add" in query and "to my to-do list" in query: return "add_todo"
    if "what's on my to-do list" in query or "read my to-do list" in query: return "read_todo"
    if "clear my to-do list" in query: return "clear_todo"
    if "start dictation" in query: return "start_dictation"
    if "yank" in query or "copy that" in query: return "yank_last_response"
    if "update system" in query: return "update_system"
    # ... Add mappings for all your simple keyword commands here
    return "general_question" # Default if no keywords match
# --- NEW: Central Command Processing Function ---
# ==============================================================================
# NEW CENTRAL COMMAND PROCESSING FUNCTION
# ==============================================================================
def process_query(query):
    global last_query
    
    ui.show_user_input(query)
    last_query = query

    # --- High Priority Commands ---
    if "wanisah quit" in query or "exit" in query:
        speak("Goodbye, sir.")
        mic.terminate()
        exit()
    
    if "continue" in query:
        if 'last_spoken_text' in globals() and last_spoken_text: speak(last_spoken_text)
        else: speak("There is nothing to continue, sir.")
        return

    # --- Intelligent Router ---
    pro_triggers = ["analyze", "think about", "in detail", "give me a detailed answer", "explain deeply"]
    
    # 1. Check for Pro Model trigger first
    use_pro = False
    for trigger in pro_triggers:
        if query.startswith(trigger):
            use_pro = True
            query = query.replace(trigger, "").strip() # Remove trigger phrase for the AI
            break
    if use_pro:
        speak("Thinking, sir.")
        chat(query, model_type='pro')
        return

    # 2. Use the new fuzzy router to find the intent for tool commands
    intent = router.find_intent(query)
    
    # 3. Execute the command if an intent was found
    handled = command_hub.execute_command(
        intent=intent, 
        query=query, 
        speak=speak, 
        takeCommand=takeCommand,
        main_module=sys.modules[__name__],
        last_spoken_text=last_spoken_text
    )
    
    # 4. If no tool command was handled, default to Flash model for conversation
    if not handled:
        chat(query, model_type='flash')


# ==============================================================================
# MAIN EXECUTION LOOP
# ==============================================================================
if __name__ == '__main__':
    initialize_gemini()
    start_piper_servers()
    threading.Thread(target=keyboard_listener_thread, daemon=True).start()
    
    ui.set_status("Wanisah is ready. | MODE: VOICE | PTT: Right CTRL | Toggle Mode: CTRL+D | Yank: CTRL+Y+Y")
    speak("System online.")
    
    is_recording = False
    
    while True:
        if mode == 'voice':
            # (Voice mode PTT logic is unchanged)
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
                
                if query:
                    process_query(query)
                
                ui.set_status("Wanisah is ready. | MODE: VOICE | PTT: Right CTRL | Toggle Mode: CTRL+M | Yank: CTRL+Y+Y")

        elif mode == 'text':
            # (Text mode logic is unchanged)
            ui.set_status("Writing Mode Active — Type your input below and press Enter.")
            try:
                query = input(">> ").strip().lower()
                if query:
                    process_query(query)
            except (KeyboardInterrupt, EOFError):
                toggle_mode()
                continue
        
        time.sleep(0.05)
