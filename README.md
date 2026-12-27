# LLM Chatbot — Python & Groq API

A terminal-based AI chatbot built with Python and the Groq API. It combines a large language model, conversation memory, a configurable system prompt, and custom Python tools in a modular application.

## Project Objective

I built this project to understand how LLM-powered applications work internally, beyond simple prompt-and-response interactions. My goal was to explore API integration, conversation context, function calling, and the connection between language models and traditional Python programs without using an agent framework.

## Features

- Interactive terminal chatbot with multi-turn conversations.
- Session-based memory using a Python list of messages.
- Configurable model and system prompt (currently a DSA tutor).
- Automatic model-directed tool selection and execution.
- Calculator for arithmetic operations, including modulo.
- Current date and time from the local computer.
- Note-taking tool that appends notes to a local text file.
- Conversation history command and model-listing utility.

## Technology Stack

| Technology | Purpose |
| --- | --- |
| Python | Application logic and tool implementation |
| Groq API / Python SDK | LLM inference and function calling |
| GPT-OSS 20B (`openai/gpt-oss-20b`) | Configured language model |
| JSON | Decoding tool-call arguments |
| `datetime` | Retrieving local date and time |
| Python lists and dictionaries | Managing conversation context |
| Text file | Persistent note storage |

## System Architecture

```mermaid
flowchart TD
    U[User / Terminal] --> C[chatbot.py]
    C --> M[Messages list]
    P[config.py: Model and system prompt] --> L[llm.py]
    P --> C
    M --> L
    L --> G[Groq API: GPT-OSS 20B]
    G --> D{Tool call requested?}
    D -->|No| A[Final assistant response]
    A --> M
    A --> U
    D -->|Yes| T[tools.py: Tool dispatcher]
    T --> X[calculator.py]
    T --> Y[time_tool.py]
    T --> Z[add_note.py]
    Z --> N[(notes.txt)]
    X --> R[Tool result message]
    Y --> R
    Z --> R
    R --> M
```

The LLM selects tools and supplies their arguments. The Python application executes the functions locally and returns their results to the LLM. The model can then generate a final answer or request another tool.

## Project Structure

```text
LLM-Chat_Bot/
├── chatbot.py       # Terminal interface and conversation history
├── llm.py           # Groq API integration and tool-calling loop
├── config.py        # Model and system prompt
├── tools.py         # Tool schemas, registry and execution
├── calculator.py    # Arithmetic operations
├── time_tool.py     # Local date and time
├── add_note.py      # Append notes to a text file
├── list_models.py   # List available Groq models
├── README.md        # Project documentation
└── notes.txt        # Created locally when a note is saved
```

## How I Implemented the Chatbot

1. **LLM integration:** I connected the application to Groq using its Python SDK and authenticated with an environment variable.
2. **System prompt:** I placed the model ID and chatbot instructions in `config.py` to separate configuration from application logic.
3. **Conversation memory:** I initialized a messages list with the system prompt and appended user inputs, assistant replies and tool-related messages.
4. **Custom tools:** I implemented separate Python functions for arithmetic, local time and note-taking, and defined JSON schemas describing their inputs.
5. **Tool execution:** I registered the schemas and callable functions in `tools.py`. When the model requests a tool, the dispatcher decodes its arguments and runs the matching Python function.
6. **Agent loop:** I used a loop in `llm.py` to send tool results back to the model until it returns a response without further tool calls.
7. **Terminal interface:** I added an interactive input loop with commands to display chat history and exit the program.

## How Conversation Memory Works

Each API request includes the messages accumulated during the current session. The roles have different purposes:

| Role | Purpose |
| --- | --- |
| `system` | Defines the assistant's behaviour |
| `user` | Stores the user's questions |
| `assistant` | Stores model replies and tool-call requests |
| `tool` | Stores results associated with a tool-call ID |

This enables context-aware follow-up questions. The conversation list lives in RAM and resets when the application exits. Notes are stored separately on disk and are not automatically retrieved into model context.

## Available Tools

| Function | Description |
| --- | --- |
| `calculation(a, b, operation)` | Supports addition, subtraction, multiplication, division and modulo; checks division/modulo by zero |
| `get_current_time()` | Returns the current local date and time |
| `add_note()` | Prompts for note text in the terminal and appends it to `notes.txt` |

To add a new tool, implement a Python function, define its schema, and register both in `TOOLS` and `TOOL_FUNCTIONS` in `tools.py`.

## Installation and Usage

### 1. Clone the repository

```bash
git clone https://github.com/lalithsiddartha-24/LLM-Chat_Bot.git
cd LLM-Chat_Bot
```

### 2. Create and activate a virtual environment

For Windows using Git Bash:

```bash
python -m venv .venv
source .venv/Scripts/activate
```

For Linux or macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure your Groq API key

Create a key at [Groq Console](https://console.groq.com/keys), then create a `.env` file in the project root:

```bash
GROQ_API_KEY=your_api_key_here
```

The application loads `.env` with `python-dotenv`. A `GROQ_API_KEY` already set in the process environment takes precedence.

Do not commit API keys, private notes or virtual environments to GitHub. The repository ignores `.env`.

### 5. Index documents and run the RAG app

Place PDF files in the `data` directory, then run:

```bash
python rag_pipeline.py
streamlit run app.py
```

The first command indexes the PDFs, saves chunks in `chroma_db`, and asks one sample question through Groq. Run it again after changing the PDFs.

### 6. Run the terminal chatbot

```bash
python chatbot.py
```

To list models available to your Groq account:

```bash
python list_models.py
```

The model and system prompt can be changed in `config.py`.

## Example Usage

Try these prompts in the chatbot:

```text
You: Explain binary search with an example.
You: What is its time complexity?
You: Calculate 125 multiplied by 8.
You: What is the current time?
You: Add a note.
Enter your note: Practice binary search tomorrow.
You: history
You: exit
```

This is an illustrative session; the model decides whether to invoke a tool, and its responses may vary.

## What I Learned

- How an LLM API differs from a standalone language model.
- How system prompts and message history influence model responses.
- How JSON schemas connect model-generated tool requests with Python functions.
- How to build a tool-execution loop and return results to an LLM.
- How to separate configuration, interface, API integration and business logic into modules.

## Current Limitations and Future Improvements

- Chat memory is session-based; persistent conversation storage is a future improvement.
- Notes are written locally, but a note-retrieval tool is not implemented.
- Long conversations are not yet summarized or trimmed.
- The tool-calling loop has no explicit iteration limit.
- Future additions could include automated tests, improved error handling, streaming, a web interface and retrieval-augmented generation (RAG).

## Author

**Lalith Siddartha** — [GitHub](https://github.com/lalithsiddartha-24)
