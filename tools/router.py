# tools/router.py
from thefuzz import process

# This dictionary maps canonical phrases to the intent names from command_hub
INTENT_MAP = {
    # Web & Browser
    "open youtube": "open_youtube",
    "open google": "open_google",
    "search for": "search_google",
    "look up": "search_google",

    # File Management & Desktop
    "open file manager": "open_file_manager",
    "open terminal": "open_terminal",
    "open rofi": "open_rofi",
    "switch workspace": "switch_workspace",
    "take a screenshot": "take_screenshot",

    # System Control & Info
    "update my system": "update_system",
    "what time is it": "get_time",
    "what is my cpu usage": "get_cpu_usage", # Spelled out for better voice matching
    "what is my memory usage": "get_memory_usage",
    "shutdown the computer": "shutdown_system",
    "reboot the computer": "reboot_system",
    "lock the screen": "lock_screen",

    # Multimedia
    "increase volume": "increase_volume",
    "decrease volume": "decrease_volume",
    "mute volume": "mute_volume",
    
    # Productivity & Tools
    "what is the weather in": "get_weather",
    "calculate": "calculate",
    "send an email": "send_email",
    "add to my to do list": "add_todo", # Spelled out
    "what is on my to do list": "read_todo",
    "clear my to do list": "clear_todo",
    "start dictation": "start_dictation",
    "yank last response": "yank_last_response",
    "copy that": "yank_last_response",
    
    # Language & Control
    "switch to turkish": "switch_language_tr",
    "switch to english": "switch_language_en",
}

def find_intent(query, threshold=80):
    """
    Finds the best matching intent for a query using fuzzy string matching.
    Returns a specific intent name or 'general_question' if no good match is found.
    """
    # The process.extractOne function finds the best match from a list of choices
    # It returns a tuple: (choice, score)
    best_match, score = process.extractOne(query, INTENT_MAP.keys())
    
    print(f"Fuzzy Match: Matched '{query}' with '{best_match}' (Score: {score})")
    
    if score >= threshold:
        return INTENT_MAP[best_match]
    
    # If no match is confident enough, it's a general question
    return "general_question"
