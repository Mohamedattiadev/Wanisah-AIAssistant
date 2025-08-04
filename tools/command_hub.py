# tools/command_hub.py
from . import local_commands, web_commands, system_control, multimedia
from . import email_service, todo_service, weather, calculator

# The master dictionary mapping all intent names to their functions
COMMANDS = {
    # Local & Desktop
    "open_rofi": local_commands.open_rofi,
    "open_terminal": local_commands.open_terminal,
    "open_file_manager": local_commands.open_file_manager,
    "switch_workspace": local_commands.switch_workspace,
    "get_time": local_commands.get_time,
    "get_cpu_usage": local_commands.get_cpu_usage,
    "get_memory_usage": local_commands.get_memory_usage,

    # System Control
    "update_system": system_control.update_system,
    "take_screenshot": system_control.take_screenshot,
    "shutdown_system": system_control.shutdown_system,
    "reboot_system": system_control.reboot_system,
    
    # Web Commands
    "open_youtube": web_commands.open_youtube,
    "open_google": web_commands.open_google,
    "search_google": web_commands.search_google,

    # Multimedia
    "increase_volume": multimedia.increase_volume,
    "decrease_volume": multimedia.decrease_volume,
    "mute_volume": multimedia.mute_volume,

    # Tool Services
    "get_weather": weather.get_weather,
    "calculate": calculator.calculate,
    "send_email": email_service.send_email_flow,
    "add_todo": todo_service.add_todo,
    "read_todo": todo_service.read_todo,
    "clear_todo": todo_service.clear_todo,
}

def route_command(query, speak, takeCommand, main_module):
    """
    Checks a query against a list of predefined commands and executes the matched one.
    This is a fast, offline, keyword-based router.
    Returns True if a command was handled, False otherwise.
    """
    # Order matters. More specific commands should come first.
    
    # Tool Services that need arguments
    if "weather in" in query:
        city = query.replace("weather in", "").strip()
        weather.get_weather(city, speak)
        return True
    elif "calculate" in query or ("what is" in query and any(c in query for c in "+-*/")):
        result = calculator.calculate(query)
        speak(result)
        return True
    elif "send an email" in query:
        # Pass the takeCommand function to the email service
        email_service.send_email_flow(speak, takeCommand)
        return True
    elif "add" in query and "to my to-do list" in query:
        task = query.split("to my to-do list")[0].replace("add", "").strip()
        if task: todo_service.add_todo(task, speak)
        else: speak("What is the task?")
        return True
    elif "what's on my to-do list" in query or "read my to-do list" in query:
        todo_service.read_todo(speak)
        return True
    elif "clear my to-do list" in query:
        todo_service.clear_todo(speak)
        return True

    # System Control
    elif "update system" in query:
        system_control.update_system(speak=speak)
        return True
    elif "take screenshot" in query:
        system_control.take_screenshot(speak=speak)
        return True
    # (Add shutdown/reboot here if you want them)
        
    # Multimedia
    elif "increase volume" in query:
        multimedia.increase_volume(speak=speak)
        return True
    elif "decrease volume" in query:
        multimedia.decrease_volume(speak=speak)
        return True
    elif "mute volume" in query:
        multimedia.mute_volume(speak=speak)
        return True
        
    # Web Commands
    elif "open youtube" in query:
        web_commands.open_youtube(speak=speak)
        return True
    elif "open google" in query:
        web_commands.open_google(speak=speak)
        return True
    elif "search for" in query or "look up" in query:
        web_commands.search_google(query=query, speak=speak)
        return True
        
    # Local & Desktop
    elif "open rofi" in query:
        local_commands.open_rofi(speak=speak)
        return True
    elif "open terminal" in query:
        local_commands.open_terminal(speak=speak)
        return True
    elif "open file manager" in query:
        local_commands.open_file_manager(speak=speak)
        return True
    elif "switch workspace" in query:
        local_commands.switch_workspace(query=query, speak=speak)
        return True
    elif "what time is it" in query:
        local_commands.get_time(speak=speak)
        return True
    elif "cpu usage" in query:
        local_commands.get_cpu_usage(speak=speak)
        return True
    elif "memory usage" in query:
        local_commands.get_memory_usage(speak=speak)
        return True

    # Language Switching
    elif "switch to turkish" in query:
        main_module.current_lang = 'tr'
        speak("Tamam, Türkçe'ye geçiyorum.", lang='tr')
        return True
    elif "switch to english" in query:
        main_module.current_lang = 'en'
        speak("Okay, switching to English.", lang='en')
        return True

    return False
