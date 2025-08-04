# tools/__init__.py

class Command:
    """A class to represent a single, executable assistant command."""
    def __init__(self, function, requires_query=False, requires_takeCommand=False, requires_main_module=False, requires_last_spoken_text=False):
        self.function = function
        # These flags tell the command hub which arguments the function needs
        self.requires_query = requires_query
        self.requires_takeCommand = requires_takeCommand
        self.requires_main_module = requires_main_module
        self.requires_last_spoken_text = requires_last_spoken_text
