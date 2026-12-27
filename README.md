# RAG Assistant — Document-Based AI Chatbot

A modular Retrieval-Augmented Generation (RAG) application built from scratch in Python. It indexes PDF documents, retrieves relevant passages using vector similarity, and generates source-aware answers with the Groq API. A Streamlit web interface provides an interactive experience for querying the indexed knowledge base.

This project evolved from a terminal-based LLM chatbot into a document-grounded AI assistant with persistent vector storage, semantic retrieval, source metadata, and a web interface.

## Features

- Interactive Streamlit chat interface with session-based conversation display.
- PDF ingestion with page-level text extraction and source metadata.
- Overlapping text chunks to preserve context across chunk boundaries.
- Semantic embeddings using Sentence Transformers (`all-MiniLM-L6-v2`).
- Persistent ChromaDB vector storage and top-k similarity retrieval.
- Context-grounded generation with Groq and `openai/gpt-oss-20b`.
- Numbered source references and instructions to cite factual claims.
- Fallback response when no documents are retrieved.
- Lazy initialization of the embedding model and Groq client.
- API-key validation that disables chat and shows a warning when credentials are missing.
- A separate terminal chatbot with function calling and conversation memory.
- Unit tests for text chunking and RAG prompt construction.

## System Architecture

### 1. Document ingestion and indexing

This pipeline prepares the knowledge base. Run indexing before asking document-based questions.

```mermaid
flowchart LR
    A["PDF files in data/"] --> B["PDF loader<br/>pypdf"]
    B --> C["Page-level text<br/>and metadata"]
    C --> D["Overlapping<br/>text chunks"]
    D --> E["Sentence Transformer<br/>text embeddings"]
    D --> F["Chunk IDs and<br/>source metadata"]
    E --> G[("ChromaDB<br/>documents collection")]
    F --> G
```

### 2. Online retrieval and answer generation

During a chat request, the application embeds the question and retrieves the most relevant indexed chunks before calling the LLM.

```mermaid
flowchart TD
    U["User"] --> A["Streamlit app.py"]
    A --> Q["generate_response(query)<br/>rag_pipeline.py"]
    Q --> E["Query embedding<br/>all-MiniLM-L6-v2"]
    E --> V[("Persistent ChromaDB")]
    V --> R["Top-k ranked chunks<br/>with metadata"]
    R --> D{"Results available?"}
    D -->|No| X["Fallback response"]
    D -->|Yes| C["Build numbered source context"]
    C --> P["System prompt + context + question"]
    P --> L["Groq LLM<br/>openai/gpt-oss-20b"]
    L --> Y["Generated response"]
    X --> A
    Y --> A
    A --> H["Session state<br/>chat display history"]
    A --> U
```

Indexing and retrieval use the same embedding model and persistent collection. The LLM receives the retrieved context rather than the entire PDF collection.

## How the RAG Pipeline Works

| Stage | Implementation | Output |
| --- | --- | --- |
| Load | `load_pdfs_from_directory()` | Page-level text, PDF path and page number |
| Chunk | `text_splitter()` | Overlapping text segments |
| Embed | `get_embedding()` | Numerical vectors representing text |
| Store | `index_document()` | ChromaDB records with text, vectors, IDs and metadata |
| Retrieve | `query_documents()` | Ranked document chunks and their metadata |
| Generate | `generate_response()` | Answer based on a prompt containing retrieved sources |
| Display | `app.py` | Streamlit conversation and session history |

### Ingestion

Each PDF is read page by page. Empty pages are skipped during indexing. Text is split into chunks of **1,000 characters** with **200 characters of overlap** by default, so adjacent chunks share some context.

Each indexed chunk has an embedding and metadata such as:

```python
{
    "page_number": 3,
    "file_path": "data/python.pdf",
    "chunk_index": 0
}
```

The path above is illustrative; the stored value comes from the loader. The chunk ID is constructed from the file path, page number and chunk index. ChromaDB's `upsert()` inserts new records or updates existing records with matching IDs.

### Semantic retrieval

When a question is submitted:

1. The same Sentence Transformer creates its embedding.
2. ChromaDB searches the `documents` collection and returns the top three matching chunks by default.
3. The application preserves ChromaDB's nearest-to-farthest ranking (L2 distance in the current default collection configuration).
4. Retrieved documents and metadata are combined into a numbered source context:

```text
[Source 1]
<Retrieved text>
Source details: {'page_number': 3, 'file_path': '...', 'chunk_index': 0}

[Source 2]
<Retrieved text>
Source details: {...}
```

The current implementation does not apply a minimum relevance threshold. If there are no retrieved documents, it returns a fallback without calling the LLM.

### Answer generation

The system prompt in `config.py` instructs the LLM to:

- Answer strictly using the retrieved context.
- Avoid filling missing information with pretrained knowledge.
- Cite claims using the numbered references, such as `[Source 1]`.
- Respond with the following message when the context is insufficient:

> The answer is not available in the provided documents.

These instructions improve grounding, but generated claims and citations still require validation. The current UI displays citation labels in the response; it does not yet provide a separate clickable source panel.

## Streamlit Chat Interface

The web application uses:

| Streamlit component | Purpose |
| --- | --- |
| `st.chat_input()` | Receive a document-related question |
| `st.chat_message()` | Display user and assistant messages |
| `st.session_state` | Preserve displayed chat history across script reruns |
| `st.spinner()` | Indicate that retrieval and generation are in progress |
| `st.warning()` | Report missing Groq API configuration |

The chat input is disabled when `GROQ_API_KEY` is missing. The Groq client is created when a response is requested, and the embedding model is loaded on first use.

**Important distinction:** Streamlit preserves the visible conversation, but the RAG pipeline currently sends only the latest question and retrieved context to the LLM. Conversational RAG memory is not yet implemented.

## Technology Stack

| Technology | Role |
| --- | --- |
| Python | Application and orchestration logic |
| Streamlit | Web chat interface |
| pypdf | PDF text extraction |
| Sentence Transformers | Semantic text embeddings |
| all-MiniLM-L6-v2 | Embedding model |
| ChromaDB | Persistent vector database |
| Groq Python SDK | LLM inference and tool calling |
| GPT-OSS 20B (`openai/gpt-oss-20b`) | Configured generation model |
| python-dotenv | Environment variable management |
| unittest | Automated unit tests |

## Project Structure

```text
LLM-Chat_Bot/
|-- app.py                 # Streamlit chat interface
|-- rag_pipeline.py        # Indexing, retrieval and response generation
|-- document_loader.py     # Extract text and metadata from PDFs
|-- chunking.py            # Character-based overlapping chunking
|-- embedding.py           # Cached Sentence Transformer model
|-- llm.py                 # Groq integration and tool-calling loop
|-- config.py              # LLM configuration and grounding instructions
|-- chatbot.py             # Standalone terminal chatbot
|-- tools.py               # Function schemas and tool dispatcher
|-- calculator.py          # Arithmetic tool
|-- time_tool.py           # Current local date/time tool
|-- add_note.py            # Terminal-based note-taking tool
|-- ingestion.py           # Earlier ingestion experiment
|-- vector_store.py        # Earlier vector database experiment
|-- index_document.py      # Earlier chunking/embedding experiment
|-- sematic_search.py      # Earlier cosine-similarity search experiment
|-- similarity.py          # Cosine-similarity helper
|-- list_models.py         # Legacy model-listing script
|-- data/                  # PDF documents
|-- chroma_db/             # Persistent vector database
|-- tests/
|   |-- test_chunking.py
|   `-- test_rag_pipeline.py
|-- requirements.txt
|-- .gitignore
`-- README.md
```

The main application entry point is `app.py`. The active RAG implementation is `rag_pipeline.py`; the earlier experimental scripts are retained for learning and are not required to run the web app.

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/lalithsiddartha-24/LLM-Chat_Bot.git
cd LLM-Chat_Bot
```

### 2. Create and activate a virtual environment

Windows (Git Bash):

```bash
python -m venv .venv
source .venv/Scripts/activate
```

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

On the first embedding request, the model may need to download its weights. Internet access is required if the weights are not already cached.

### 4. Configure the Groq API key

Create a key from the [Groq Console](https://console.groq.com/keys) and save it in a `.env` file in the project root:

```dotenv
GROQ_API_KEY=your_api_key_here
```

The application loads `.env` using `python-dotenv`. An existing environment variable takes precedence.

Do not share the real key or commit `.env` to Git. The existing repository ignores `.env`.

To check whether the key is configured without printing it:

```bash
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('Key configured' if os.getenv('GROQ_API_KEY') else 'Key missing')"
```

### 5. Index your PDF documents

Place text-based PDF files in the `data/` directory. From the project root, run:

```bash
python -c "from pathlib import Path; from rag_pipeline import index_document; index_document(Path('data').resolve())"
```

This indexes the PDFs without making a generation request to Groq. Alternatively, `python rag_pipeline.py` indexes the PDFs and runs a sample question.

The vector database is created or updated in `chroma_db/`. Existing indexed records persist between restarts, so there is no need to reindex on every chat request. Reindex after adding or changing documents. Removed documents or old chunks may require explicit cleanup because upserting does not automatically delete obsolete records.

### 6. Launch the web application

```bash
python -m streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) or the local address printed in the terminal. Press Ctrl+C to stop the server.

Ask questions related to your indexed PDFs.

## Example Query

If the knowledge base includes Python learning material:

```text
User: What is inheritance in Python?

Assistant: Inheritance allows a class to reuse or extend
the behavior of another class. [Source 1]
```

This is an illustrative response, not a recorded output. Actual answers and source references depend on the indexed documents and retrieved passages.

## Terminal Chatbot and Function Calling

The original terminal-based interface is still included:

```bash
python chatbot.py
```

It maintains a list of system, user, assistant and tool messages. Supported commands include `history` and `exit`.

The shared LLM wrapper supports model-directed function calling. The available tools are:

| Tool | Functionality |
| --- | --- |
| `calculation(a, b, operation)` | Addition, subtraction, multiplication, division and modulo |
| `get_current_time()` | Returns the current local date and time |
| `add_note()` | Prompts for input in the terminal and appends it to `notes.txt` |

The terminal chatbot uses the current document-answering system prompt, but it does not run the retrieval pipeline. The note-taking tool also depends on terminal input and should not be treated as a web-compatible feature.

The shared wrapper currently makes the same tools available during RAG generation. A future improvement is to separate or disable tools for strictly document-grounded web requests.

## Testing

Run the existing unit tests from the project root:

```bash
python -m unittest discover -s tests -v
```

The test suite checks:

- Overlapping chunk boundaries and invalid chunking parameters.
- Preservation of retrieved source order and source identifiers in prompts.
- The fallback response when no documents are returned.

The RAG tests mock retrieval and the LLM call; they do not establish end-to-end retrieval accuracy or require a live Groq response.

## Troubleshooting

| Issue | What to check |
| --- | --- |
| Blank page or missing-key warning | Confirm `.env` or the process environment contains `GROQ_API_KEY`, then restart Streamlit |
| Streamlit command not recognized | Activate the virtual environment and try `python -m streamlit run app.py` |
| No relevant answers | Check that PDFs have been indexed and contain extractable text |
| Slow first request | The embedding model may be loading or downloading its weights |
| Answers unsupported by sources | Inspect retrieved chunks; the system prompt is not a guarantee of factual grounding |
| Model-listing script fails | The legacy `list_models.py` still imports a module-level client that was removed during lazy initialization; it needs an update |

For repository hygiene, consider adding `.venv/`, `__pycache__/`, generated `chroma_db/` files and private documents or notes to `.gitignore`. Already tracked files require separate cleanup if you want Git to stop tracking them.

## What I Learned

- How LLM APIs, system prompts and function-calling loops operate.
- How to extract and structure PDF content with page-level metadata.
- How chunking strategies influence retrieval context.
- How vector embeddings represent semantic similarity.
- How persistent vector databases support document retrieval.
- How to construct a RAG pipeline without relying on a high-level orchestration framework.
- How to connect a Python AI backend to a Streamlit interface.
- How session-state memory differs from LLM conversation memory.
- How lazy initialization and mocked unit tests improve application reliability.

## Roadmap

- [x] Terminal-based LLM chatbot
- [x] Custom tools and tool calling
- [x] PDF ingestion and overlapping chunking
- [x] Semantic embeddings and persistent ChromaDB storage
- [x] Document-based question answering
- [x] Source-aware prompt construction
- [x] Streamlit chat interface
- [x] Basic automated tests
- [ ] PDF upload and indexing from the interface
- [ ] Clickable source citations with page references
- [ ] Conversational RAG memory
- [ ] Relevance thresholds, reranking and retrieval evaluation
- [ ] Separate document-only and tool-enabled LLM modes
- [ ] Token streaming and more robust error handling
- [ ] OCR for scanned PDFs and deployment

## Author

**Lalith Siddartha**  
[GitHub — lalithsiddartha-24](https://github.com/lalithsiddartha-24)
