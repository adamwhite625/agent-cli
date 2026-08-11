# Agent CLI

A next-generation AI-powered command-line assistant for software development. It combines an autonomous agent loop, built-in developer tools, semantic code search (RAG), live web search, and Model Context Protocol (MCP) extensibility into a single interactive terminal experience.

The agent interprets natural language instructions, decides which tools to invoke, executes them autonomously, and streams the final response back in real-time rendered Markdown.

**Repository:** [https://github.com/adamwhite625/agent-cli.git](https://github.com/adamwhite625/agent-cli.git)

---

## Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Setup](#setup)
- [Configuration](#configuration)
- [Usage](#usage)
  - [Starting the CLI](#starting-the-cli)
  - [Slash Commands](#slash-commands)
  - [Example Prompts](#example-prompts)
- [MCP Configuration](#mcp-configuration)
- [Running Tests](#running-tests)
- [Tech Stack](#tech-stack)
- [License](#license)

---

## Features

### Agentic Loop

- Autonomous tool-calling loop driven by an LLM (OpenAI GPT-4o-mini by default).
- The agent reasons about which tools to use, executes them, inspects the results, and iterates until the task is complete.
- Streaming Markdown output rendered live in the terminal via Rich.

### Built-in Developer Tools

| Tool            | Description                                                                           |
| --------------- | ------------------------------------------------------------------------------------- |
| **Terminal**    | Executes shell commands with a safety classifier that blocks destructive operations.  |
| **File System** | Reads, writes, edits, and lists files and directories with path traversal protection. |
| **Git**         | Runs`git status`, `git log`, `git diff`, `git add`, `git commit`, and `git checkout`. |
| **Docker**      | Lists containers, reads logs, runs images, and stops containers.                      |

### Codebase Search (RAG)

- Indexes the local codebase into a ChromaDB vector store using SentenceTransformers embeddings.
- Exposes a `code_search` tool that the agent calls to retrieve semantically relevant code snippets before answering questions about the project.

### Web Search

- Integrates the TinyFish Search API for real-time internet search.
- Supports web, news, and academic paper search types.
- The agent automatically invokes this tool when a question requires up-to-date information beyond its training data.

### Persistent Memory

- Conversation history is stored in a local SQLite database (`.voice-cli-agent/memory.db`).
- Long conversations are automatically summarized to save context window tokens while retaining important information.
- Session management allows reviewing past interactions.

### MCP Extensibility

- Built-in MCP (Model Context Protocol) client that connects to external MCP servers via stdio transport.
- MCP tools are automatically discovered, converted into the internal `BaseTool` interface, and registered alongside native tools.
- Pre-configured for GitHub and PostgreSQL MCP servers (bring your own API keys).

---

## Project Structure

```
agent-cli/
|-- configs/
|   |-- mcp_config.json              # MCP server declarations
|-- src/
|   |-- main.py                       # Application entry point
|   |-- agent/
|   |   |-- orchestrator.py           # Core agentic loop (LLM + tool execution)
|   |-- cli/
|   |   |-- app.py                    # Interactive chat loop and lifecycle
|   |   |-- commands.py               # Slash command handlers
|   |   |-- renderer.py               # Terminal rendering (Rich console)
|   |-- conversation/
|   |   |-- manager.py                # Conversation state and LLM context builder
|   |-- domain/
|   |   |-- memory.py                 # Domain models for memory persistence
|   |   |-- message.py                # Message and Role domain models
|   |-- infrastructure/
|   |   |-- config.py                 # Pydantic Settings configuration loader
|   |   |-- event_bus.py              # Internal event bus for decoupled communication
|   |   |-- logger.py                 # Loguru-based structured logging
|   |   |-- llm/
|   |   |   |-- factory.py            # LLM provider factory
|   |   |   |-- openai_provider.py    # OpenAI API integration
|   |   |-- mcp/
|   |       |-- bridge.py             # Converts MCP tools to BaseTool instances
|   |       |-- client_manager.py     # Manages MCP server connections and lifecycle
|   |-- memory/
|   |   |-- manager.py                # SQLite-backed session and message persistence
|   |   |-- summarizer.py             # Context summarization for long conversations
|   |-- prompts/
|   |   |-- system_prompt.py          # System prompt definition
|   |-- rag/
|   |   |-- indexer.py                # Codebase scanner and chunker
|   |   |-- vector_store.py           # ChromaDB vector store wrapper
|   |-- tools/
|       |-- base.py                   # BaseTool abstract class and ToolResult model
|       |-- registry.py               # Tool registry and MCP tool loader
|       |-- terminal.py               # Terminal command execution tool
|       |-- file_system.py            # File system operations tool
|       |-- git.py                    # Git operations tool
|       |-- docker.py                 # Docker management tool
|       |-- code_search.py            # RAG-powered code search tool
|       |-- web_search.py             # TinyFish web search tool
|-- tests/
|   |-- test_agent/                   # Orchestrator unit tests
|   |-- test_config.py                # Configuration tests
|   |-- test_conversation.py          # Conversation manager tests
|   |-- test_infrastructure/          # MCP bridge tests
|   |-- test_memory/                  # Memory and summarizer tests
|   |-- test_rag/                     # Indexer and code search tests
|   |-- test_tools/                   # Tool-specific unit tests
|-- .env.example                      # Environment variable template
|-- environment.yml                   # Conda environment definition
|-- pyproject.toml                    # Project metadata and dependencies
|-- ruff.toml                         # Linter configuration
```

---

## Prerequisites

- Python 3.11 or higher
- Conda (recommended) or any Python virtual environment manager
- Node.js 18+ (required only if using MCP servers)
- An OpenAI API key

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/adamwhite625/agent-cli.git
cd agent-cli
```

### 2. Create the conda environment

```bash
conda env create -f environment.yml
conda activate ai_cli
```

### 3. Install project dependencies

```bash
pip install -e .
```

### 4. Configure environment variables

Copy the example file and fill in your API keys:

```bash
cp .env.example .env
```

At minimum, set your `OPENAI_API_KEY` in the `.env` file. See the [Configuration](#configuration) section for all available options.

### 5. Run the application

```bash
python src/main.py
```

---

## Configuration

All configuration is managed through environment variables in the `.env` file.

| Variable                       | Required | Default       | Description                                               |
| ------------------------------ | -------- | ------------- | --------------------------------------------------------- |
| `OPENAI_API_KEY`               | Yes      | -             | OpenAI API key for the LLM provider.                      |
| `LLM_PROVIDER`                 | No       | `openai`      | LLM provider identifier.                                  |
| `LLM_MODEL`                    | No       | `gpt-4o-mini` | Model name to use for completions.                        |
| `LOG_LEVEL`                    | No       | `INFO`        | Logging verbosity (`DEBUG`, `INFO`, `WARNING`, `ERROR`).  |
| `MAX_HISTORY_LENGTH`           | No       | `20`          | Maximum conversation messages sent to the LLM.            |
| `TINYFISH_API_KEY`             | No       | -             | TinyFish API key. Enables the`web_search` tool.           |
| `GITHUB_PERSONAL_ACCESS_TOKEN` | No       | -             | GitHub PAT. Enables GitHub MCP tools.                     |
| `POSTGRES_DATABASE_URL`        | No       | -             | PostgreSQL connection string. Enables Postgres MCP tools. |

---

## Usage

### Starting the CLI

```bash
python src/main.py
```

The application launches an interactive prompt where you type natural language instructions. The agent processes your input, decides which tools to call (if any), and streams the response back as formatted Markdown.

### Slash Commands

| Command     | Description                                              |
| ----------- | -------------------------------------------------------- |
| `/help`     | Display the welcome screen and available commands.       |
| `/clear`    | Clear the current conversation context.                  |
| `/model`    | Show the active LLM provider and model name.             |
| `/history`  | Print the current session message history.               |
| `/sessions` | List recent conversation sessions from the database.     |
| `/index`    | Manually trigger codebase indexing for RAG search.       |
| `/exit`     | Shut down the application and close all MCP connections. |

### Example Prompts

**Code generation and editing:**

```
Create a Python utility function that parses ISO 8601 date strings.
Refactor the AgentOrchestrator class to use dependency injection.
```

**Codebase understanding (RAG):**

```
How does the tool registry work in this project?
Find all files related to conversation management.
```

**Git and DevOps:**

```
Check git status and commit all staged changes with a descriptive message.
Show me the last 5 git commits.
```

**Web search:**

```
What is the latest stable version of Python?
Search for the TinyFish API documentation.
```

**MCP tools (requires tokens configured):**

```
List open issues on the repository owner/repo.
Show all tables in the connected PostgreSQL database.
```

---

## MCP Configuration

MCP servers are declared in `configs/mcp_config.json`. Each entry specifies the command to launch the server, its arguments, and the environment variables it requires.

```json
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_PERSONAL_ACCESS_TOKEN": ""
      }
    },
    "postgres": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-postgres"],
      "env": {
        "POSTGRES_DATABASE_URL": ""
      }
    }
  }
}
```

Environment variable values are automatically injected from the `.env` file at startup. If a required variable is missing, the server is skipped with a warning.

To add a new MCP server, append a new entry to this file and set its required environment variables in `.env`.

---

## Running Tests

The project uses pytest with async support. Run the full test suite with:

```bash
pytest tests/ -v
```

Current test coverage spans the orchestrator, configuration, conversation manager, memory persistence, RAG indexing, all built-in tools, web search, and the MCP bridge.

---

## Tech Stack

| Component     | Technology                  |
| ------------- | --------------------------- |
| Language      | Python 3.11                 |
| LLM Provider  | OpenAI (GPT-4o-mini)        |
| CLI Framework | prompt-toolkit, Rich        |
| Configuration | Pydantic Settings           |
| Logging       | Loguru                      |
| Vector Store  | ChromaDB                    |
| Embeddings    | SentenceTransformers        |
| Web Search    | TinyFish Search API (httpx) |
| MCP Client    | mcp (official Python SDK)   |
| Testing       | pytest, pytest-asyncio      |
| Linting       | Ruff                        |
