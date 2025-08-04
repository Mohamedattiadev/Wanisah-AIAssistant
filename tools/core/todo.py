# tools/core/todo.py
import os
from tools import Command

TODO_FILE = "~/.config/rofi/Todo_files/todos.md"

def add_todo(query, speak, takeCommand, **kwargs):
    """Adds a task to the todo.txt file, asking for it if not provided."""
    task = query.split("to my to-do list")[0].replace("add", "").strip()
    if not task:
        speak("What is the task you would like to add?")
        task = takeCommand()

    if task:
        with open(TODO_FILE, "a") as f:
            f.write(f"- {task}\n")
        speak(f"I've added '{task}' to your to-do list.")
    else:
        speak("No task provided. Action cancelled.")

def read_todo(speak, **kwargs):
    # (function remains the same)
    if not os.path.exists(TODO_FILE):
        speak("Your to-do list is empty, sir.")
        return
    with open(TODO_FILE, "r") as f:
        tasks = f.readlines()
    if not tasks:
        speak("Your to-do list is empty, sir.")
    else:
        speak("Here is what's on your to-do list:")
        for item in tasks:
            speak(item.strip())

# def clear_todo(speak, **kwargs):
#     # (function remains the same)
#     if os.path.exists(TODO_FILE):
#         os.remove(TODO_FILE)
#         speak("I have cleared your to-do list.")
#     else:
#         speak("You have no to-do list to clear, sir.")

# --- Command Registration ---
COMMANDS = [
    Command(add_todo, requires_query=True, requires_takeCommand=True),
    Command(read_todo),
    # Command(clear_todo),
]
