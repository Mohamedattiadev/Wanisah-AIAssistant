# tools/command_hub.py

# Import all your tool modules from their subdirectories
from .core import calculator, dictation, email, todo, weather
from .system import desktop, media, system, web, info # Add 'system'

# A list of all modules that contain a COMMANDS list
ALL_TOOL_MODULES = [
  calculator, dictation, email, todo, weather,
    desktop, media, system, web, info # Add 'system
]

# --- Master Command Registry ---
# Automatically discovers and registers commands from all imported tool modules
COMMAND_REGISTRY = {}
for module in ALL_TOOL_MODULES:
    if hasattr(module, 'COMMANDS'):
        for cmd in module.COMMANDS:
            # Use the function's name as its unique identifier (intent)
            COMMAND_REGISTRY[cmd.function.__name__] = cmd

def execute_command(intent, **kwargs):
    """
    Looks up the intent in the registry and executes the command with only the required arguments.
    Returns True if the command was found and executed, False otherwise.
    """
    if intent not in COMMAND_REGISTRY:
        return False

    command = COMMAND_REGISTRY[intent]
    
    # Dynamically build the dictionary of arguments to pass to the function
    args_to_pass = {'speak': kwargs.get('speak')} # 'speak' is almost always needed
    
    if command.requires_query:
        args_to_pass['query'] = kwargs.get('query')
    if command.requires_takeCommand:
        args_to_pass['takeCommand'] = kwargs.get('takeCommand')
    if command.requires_main_module:
        args_to_pass['main_module'] = kwargs.get('main_module')
    if command.requires_last_spoken_text:
        args_to_pass['last_spoken_text'] = kwargs.get('last_spoken_text')

    try:
        # Execute the function with the prepared arguments
        command.function(**args_to_pass)
        return True
    except Exception as e:
        import traceback
        print(f"Error executing command '{intent}': {e}")
        traceback.print_exc() # Print full traceback for debugging
        kwargs.get('speak')(f"I'm sorry, sir. I encountered an error with the {intent.replace('_', ' ')} command.")
        return True # Return True because we handled the command, even though it failed
