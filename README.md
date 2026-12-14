# Gabriel Moura — AI & Software Engineering Portfolio (`gabriel-portfolio-web`)

Personal developer portfolio built with **FastAPI**, **Tailwind CSS**, and the **Model Context Protocol (MCP)**. Instead of relying solely on static descriptions, the application connects directly to my remote MCP knowledge server (`portfolio-knowledge-mcp`) over **Streamable HTTP** to answer recruiters' and engineers' questions in real time using **Hybrid RAG (ChromaDB + BM25)** and **OpenAI (`gpt-4o-mini`)**.

## Features

- **Editorial Minimalist Layout:** Clean single-page showcase highlighting academic background, certifications, production experience, and open-source AI/backend systems.
- **Live MCP Knowledge Agent (`/api/chat`):** Queries `search_knowledge` on the remote MCP server (`portfolio-knowledge-mcp.onrender.com/mcp`) to ground responses in real project documentation.
- **Direct Resume Access (`/resume`):** Serves an up-to-date downloadable PDF resume directly from the backend.
- **Zero-Backend Direct Contact:** Pre-formatted handoff allowing visitors to send inquiries directly via WhatsApp or Email.

## Tech Stack

- **Backend:** Python 3.12+, FastAPI, Uvicorn, Jinja2, HTTPX, Pydantic
- **AI & Retrieval:** Official `mcp` Python SDK (`streamable_http_client`), OpenAI Chat Completions API (`gpt-4o-mini`)
- **Frontend:** HTML5, Tailwind CSS, Vanilla JavaScript
- **Deployment:** Docker (configured for Render / Hugging Face Spaces)

## Project Structure

```text
gabriel-portfolio-web/
├── app/
│   ├── static/
│   │   └── resume.pdf          # Downloadable PDF resume
│   ├── templates/
│   │   └── index.html          # Portfolio frontend + MCP chat + contact form
│   └── main.py                 # FastAPI app, MCP client, OpenAI grounding & routes
├── Dockerfile
├── requirements.txt
└── README.md