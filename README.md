# Voice CLI Agent

A next-generation AI-powered CLI assistant for developers.

## Features

- **Text Chat:** Communicate naturally with an AI assistant directly from your terminal.
- **Streaming Output:** Real-time character-by-character response streaming.
- **Context Management:** Automatically manages conversation history and context window limits.

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/adamwhite625/agent-cli.git
   cd agent-cli
   ```

2. **Set up the environment:**
   This project uses `conda` for environment management.
   ```bash
   conda env create -f environment.yml
   conda activate ai_cli
   ```

3. **Configuration:**
   Copy the example environment file and add your API keys:
   ```bash
   cp .env.example .env
   ```
   Open `.env` and set your `OPENAI_API_KEY`.

## Usage

Start the interactive CLI session:
```bash
python -m src.main
```

### Available Commands
- `/help` - Show help instructions
- `/clear` - Clear conversation history
- `/model` - Show the current LLM model configuration
- `/exit` or `/quit` - Exit the application gracefully
