import os
import httpx
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

load_dotenv()

app = FastAPI(title="Gabriel Moura | AI & Software Engineering Portfolio")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

MCP_SERVER_URL = os.getenv(
    "MCP_SERVER_URL", "https://portfolio-knowledge-mcp.onrender.com/mcp"
)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")


class ChatRequest(BaseModel):
    message: str


async def query_mcp_knowledge(query: str) -> str:
    """Connects to the remote MCP server over Streamable HTTP and runs search_knowledge."""
    async with streamable_http_client(MCP_SERVER_URL) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            result = await session.call_tool(
                "search_knowledge",
                arguments={"query": query, "top_k": 4},
            )
            if not result.content:
                return "No matching context found in the knowledge base."
            return "\n\n".join(
                block.text for block in result.content if hasattr(block, "text")
            )


async def generate_openai_answer(user_question: str, context: str) -> str:
    """Generates a grounded answer using OpenAI gpt-4o-mini based on MCP context."""
    if not OPENAI_API_KEY:
        raise HTTPException(
            status_code=500, detail="OPENAI_API_KEY is not configured on the server."
        )

    system_prompt = (
        "You are the interactive AI portfolio assistant for Gabriel Moura, a Software Engineering "
        "student and AI & Automation Developer based in João Pessoa, Brazil. Answer recruiters' and "
        "engineers' questions concisely, technically, and professionally using ONLY the retrieved "
        "context from Gabriel's MCP knowledge base below. If the context does not contain the answer, "
        "say so honestly and suggest checking Gabriel's GitHub (github.com/GabrielMouraal) or writing "
        "to him via the contact form on this page. "
        "Respond in the same language as the user's question (English or Portuguese).\n\n"
        f"--- RETRIEVED MCP KNOWLEDGE BASE CONTEXT ---\n{context}"
    )

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENAI_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_question},
                ],
                "temperature": 0.3,
                "max_tokens": 500,
            },
        )
        if response.status_code != 200:
            raise HTTPException(
                status_code=502,
                detail=f"OpenAI API error: {response.status_code} - {response.text}",
            )
        data = response.json()
        return data["choices"][0]["message"]["content"]


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")


@app.get("/resume")
async def get_resume():
    pdf_path = "app/static/resume.pdf"
    if not os.path.exists(pdf_path):
        raise HTTPException(status_code=404, detail="Resume PDF not found.")
    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename="Gabriel_Moura_Resume.pdf",
    )


@app.post("/api/chat")
async def chat_endpoint(payload: ChatRequest):
    question = payload.message.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    try:
        context = await query_mcp_knowledge(question)
    except Exception as exc:
        context = (
            f"MCP server is waking up or temporarily unreachable ({exc}). "
            "Gabriel Moura is a Fullstack & AI Automation Developer with an Associate degree in "
            "Systems Analysis and Development (UNIESP), studying B.Sc. in Software Engineering (UNINTER), "
            "and certified in Python Programming by Fundação Bradesco (53h)."
        )

    answer = await generate_openai_answer(question, context)
    return {"reply": answer}