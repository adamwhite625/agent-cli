"""
Handles rendering of CLI output using the 'rich' library.
"""

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

console = Console()


def print_welcome():
    """Displays the welcome message and instructions."""
    welcome_text = (
        "Welcome to **Voice CLI Agent**!\n\n"
        "Type your message to chat. Use slash commands for special actions:\n"
        "- `/help`: Show this help message\n"
        "- `/clear`: Clear conversation history\n"
        "- `/model`: Show current LLM model\n"
        "- `/history`: View current conversation history\n"
        "- `/sessions`: Browse past conversation sessions\n"
        "- `/index`: Index the codebase for semantic search\n"
        "- `/exit` or `/quit`: Exit the application"
    )
    console.print(
        Panel(Markdown(welcome_text), title="AI Assistant", border_style="cyan")
    )


def print_user_input(text: str):
    """Renders user input."""
    console.print(f"[bold green]You:[/bold green] {text}")


def print_assistant_message(text: str):
    """Renders a complete message from the assistant."""
    console.print(Panel(Markdown(text), title="Assistant", border_style="blue"))


def print_error(text: str):
    """Renders an error message."""
    console.print(f"[bold red]Error:[/bold red] {text}")


def print_info(text: str):
    """Renders system info."""
    console.print(f"[bold yellow]System:[/bold yellow] {text}")


def get_console() -> Console:
    """Returns the rich Console instance."""
    return console
