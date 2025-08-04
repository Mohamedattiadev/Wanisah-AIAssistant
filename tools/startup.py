import os
import shutil
import textwrap
import time
from datetime import datetime

class UIManager:
    """Centered CLI UI with Doom One colors and fixed-width panels."""

    COLORS = {
    # Base
    'bg':       '\033[48;5;234m',    # Dark slate gray (softer than pure black)
    'fg':       '\033[38;5;252m',    # Off-white (better readability)
    'white':       '\033[38;5;252m',    # Off-white (better readability)
    'bold':     '\033[1m',
    'dim':      '\033[2m',
    'italic':   '\033[3m',           # Added italic style
    'underline':'\033[4m',           # Added underline
    'reset':    '\033[0m',

    # Primary Colors (more vibrant but balanced)
    'red':      '\033[38;5;203m',    # Coral red
    'green':    '\033[38;5;84m',     # Mint green (easier on eyes)
    'blue':     '\033[38;5;111m',   # Doom One–like blue
    'yellow':   '\033[38;5;227m',    # Lemon yellow
    'magenta':  '\033[38;5;200m',    # Electric pink
    'cyan':     '\033[38;5;87m',     # Sky cyan

    # Accent Colors (more distinctive)
    'orange':   '\033[38;5;209m',    # Peach orange
    'purple':   '\033[38;5;141m',    # Lavender
    'pink':     '\033[38;5;218m',    # Cotton candy
    'teal':     '\033[38;5;43m',     # Tiffany teal
    'lime':     '\033[38;5;155m',    # Neon lime
    'violet':   '\033[38;5;129m',    # Royal violet (new addition)

    # UI Feedback Colors (better differentiation)
    'success':  '\033[38;5;46m',     # Bright emerald
    'warning':  '\033[38;5;226m',    # Yellow warning sign color
    'error':    '\033[38;5;9m',      # Blood red
    'info':     '\033[38;5;45m',     # Azure blue
    'debug':    '\033[38;5;242m',    # Gray (new addition for debug messages)

    # Extended Palette (for special cases)
    'gold':     '\033[38;5;220m',    # Gold
    'silver':   '\033[38;5;248m',    # Silver
    'highlight':'\033[48;5;58m\033[38;5;230m',  # Highlight combo
}

    def __init__(self):
        self.log_lines = []
        self.status_message = "System ready"
        self.user_input = ""
        self.ai_response = []
        self._terminal_width = shutil.get_terminal_size().columns
        self._box_width = min(100, self._terminal_width - 35)  # smaller boxes
        self._content_width = self._box_width - 4

    def _clear_terminal(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def _format_timestamp(self):
        return datetime.now().strftime("%H:%M:%S")

    def _wrap_text(self, text, width=None, indent=0):
        width = width or self._content_width
        indent_str = " " * indent
        return textwrap.fill(text, width=width, subsequent_indent=indent_str)

    def _type_out(self, text, delay=0.01):
        for char in text:
            print(char, end='', flush=True)
            time.sleep(delay)
        print()

    def _draw_header(self):
        color = self.COLORS['purple']
        reset = self.COLORS['reset']
        lines = [
           
            "                                                        ",
            "                                                        ",
            "                                                        ",
            "                                                        ",
            "                                                        ",
            "                                                        ",
            " ██╗    ██╗ █████╗ ███╗   ██╗██╗███████╗ █████╗ ██╗  ██╗",
            " ██║    ██║██╔══██╗████╗  ██║██║██╔════╝██╔══██╗██║  ██║",
            " ██║ █╗ ██║███████║██╔██╗ ██║██║███████╗███████║███████║",
            " ██║███╗██║██╔══██║██║╚██╗██║██║╚════██║██╔══██║██╔══██║",
            " ╚███╔███╔╝██║  ██║██║ ╚████║██║███████║██║  ██║██║  ██║",
            "  ╚══╝╚══╝ ╚═╝  ╚═╝╚═╝  ╚═══╝╚═╝╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝",
            " Your AI assistant — Wanisah is here to assist you, sir!",

        ]
        for line in lines:
            print(f"{color}{line.center(self._terminal_width)}{reset}")
        subtitle = "NOTE: This AI is powered by Gemini + Vosk + Piper."
        print(f"{subtitle.center(self._terminal_width)}\n")

    def _draw_horizontal_rule(self, color='blue'):
        print(f"{self.COLORS[color]}{'─' * self._terminal_width}{self.COLORS['reset']}")

    def _draw_panel(self, title, content, color='blue', border_style='round'):
        color_code = self.COLORS[color]
        reset = self.COLORS['reset']
        bg = self.COLORS['bg']
        fg = self.COLORS['fg']

        borders = {
            'round': {'tl': '╭', 'tr': '╮', 'bl': '╰', 'br': '╯', 'h': '─'},
            'double': {'tl': '╔', 'tr': '╗', 'bl': '╚', 'br': '╝', 'h': '═'},
            'single': {'tl': '┌', 'tr': '┐', 'bl': '└', 'br': '┘', 'h': '─'}
        }
        b = borders[border_style]

        # Build top line with title
        title_text = f"── {title} ──"
        padding = self._box_width - len(title_text) - 2
        left_pad = padding // 2
        right_pad = padding - left_pad
        title_line = f"{b['tl']}{b['h'] * left_pad}{title_text}{b['h'] * right_pad}{b['tr']}"

        # Print top border
        print(f"{color_code}{title_line.center(self._terminal_width)}{reset}")

        # Convert content to list
        if isinstance(content, str):
            content = [content]

        # Print each content line
        for line in content:
            wrapped = self._wrap_text(line, width=self._content_width)
            for subline in wrapped.split('\n'):
                # Build padded content line
                text_inside_box = f"                 {subline.ljust(self._content_width)}  "
                line = f"{fg}{text_inside_box}{reset}"
# Center the full line (not the text), so it's aligned with the box
                print(line.center(self._terminal_width))

        # Build and print bottom border
        bottom_line = f"{b['bl']}{b['h'] * (self._box_width - 2)}{b['br']}"
        print(f"{color_code}{bottom_line.center(self._terminal_width)}{reset}\n")

    def _draw_status_bar(self):
        status_color = 'purple' if 'ready' in self.status_message.lower() else 'blue'
        symbol = '🟢' if 'ready' in self.status_message.lower() else '🟡'
        time_str = self._format_timestamp()
        status_str = f"{symbol} {self.COLORS[status_color]}{self.status_message}{self.COLORS['reset']}"
        padded_status = status_str.ljust(self._terminal_width - len(time_str) - 2)
        print(f"""




  {padded_status}🟢 {time_str}""")

        self._draw_horizontal_rule('blue')

    def _draw(self):
        self._clear_terminal()
        self._terminal_width = shutil.get_terminal_size().columns
        self._box_width = min(100, self._terminal_width - 20)
        self._content_width = self._box_width - 4

        self._draw_header()

        logs = self.log_lines[-5:] or ["No logs yet."]
        self._draw_panel("SYSTEM LOGS", logs, 'white', 'single')
        self._draw_panel("YOU", self.user_input or "Waiting for input...", 'blue', 'round')
        self._draw_panel("WANISAH", self.ai_response or ["System online...."], 'purple', 'round')

        self._draw_status_bar()

    def log(self, message, level='info'):
        color_map = {
            'info': 'purple', 'success': 'green', 'warning': 'yellow',
            'error': 'red', 'debug': 'blue'
        }
        symbol_map = {
            'info': 'ℹ', 'success': '✓', 'warning': '⚠',
            'error': '✗', 'debug': '⚙'
        }
        color = color_map.get(level, 'white')
        symbol = symbol_map.get(level, '·')
        timestamp = self._format_timestamp()
        msg = f"{symbol} {timestamp}{self.COLORS['reset']} - {message}"
        formatted = f"{self.COLORS[color]}{msg}{self.COLORS['reset']}"
        self.log_lines.append(formatted)
        self._draw()

    def set_status(self, message):
        self.status_message = message
        self._draw()

    def show_user_input(self, message):
        self.user_input = message
        self._draw()

    def show_ai_response(self, message, append=False, animated=False):
        if append and self.ai_response:
            self.ai_response.append(message)
        else:
            self.ai_response = [message]
        self._draw()

    def clear_ai_response(self):
        self.ai_response = []
        self._draw()

