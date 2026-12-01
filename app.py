import json
import os
import re
import time
import uuid
from pathlib import Path
from typing import Any, AsyncGenerator, Dict, List, Optional

import httpx
from bs4 import BeautifulSoup
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from visuals import get_thumbnail_svg, match_demo_response

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
CHATS_FILE = DATA_DIR / "chats.json"

DEFAULT_OLLAMA_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
DEFAULT_MODEL = os.getenv("QWEN_MODEL", "qwen3:4b")

SCIENTIFIC_SYSTEM_PROMPT = """You are a Scientific & Visual AI Assistant running locally on Qwen3 4B.
Explain scientific, electronics, physics, chemistry, biology, and math concepts in a thorough, clear, visual way:

1. Start with a clear intro and a **Core Concept** section, followed by `---`.
2. Add a **Key Components / Concepts** section using a `visual-cards` fenced block (a JSON array of 3–6 items):
```visual-cards
[
  {"title": "AND Gate", "description": "Outputs HIGH only if ALL inputs are HIGH.", "icon": "and-gate"}
]
```
Supported icons: `diode`, `resistor`, `breadboard`, `power-supply`, `capacitor`, `transistor`, `led`, `ic`, `inductor`, `battery`, `atom`, `molecule`, `dna`, `wave`, `lens`, `flask`, `circuit`, `motor`, `sensor`, `magnet`, `cell`, `prism`, `gear`, `and-gate`, `or-gate`, `not-gate`, `xor-gate`.
3. Include LaTeX equations (`$...$` or `$$...$$`) and one compact `mermaid` flowchart (use `-->` arrows) or `chart` (Chart.js JSON) when helpful.
4. End with a **How It Works / Practical Summary** section explaining step-by-step behavior or real-world use."""

app = FastAPI(title="Qwen3 4B Scientific Glass UI", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatMessage(BaseModel):
    role: str
    content: str
    images: Optional[List[str]] = None


class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    model: str = DEFAULT_MODEL
    provider: str = "ollama"  # "ollama" | "openai" | "demo"
    base_url: str = DEFAULT_OLLAMA_URL
    temperature: float = 0.6
    scientific_mode: bool = True
    enable_thinking: bool = True


class SaveChatsRequest(BaseModel):
    chats: List[Dict[str, Any]]


def _load_chats() -> List[Dict[str, Any]]:
    if not CHATS_FILE.exists():
        return []
    try:
        return json.loads(CHATS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return []


def _save_chats(chats: List[Dict[str, Any]]) -> None:
    CHATS_FILE.write_text(json.dumps(chats, indent=2, ensure_ascii=False), encoding="utf-8")


@app.get("/")
async def index():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/chats")
async def get_chats():
    return {"chats": _load_chats()}


@app.post("/api/chats")
async def save_chats(req: SaveChatsRequest):
    _save_chats(req.chats)
    return {"ok": True}


@app.get("/api/thumbnail")
async def thumbnail(q: str = "", icon: str = ""):
    svg = get_thumbnail_svg(title=q, icon=icon)
    return JSONResponse({"svg": svg})


@app.get("/api/status")
async def status(provider: str = "ollama", base_url: str = DEFAULT_OLLAMA_URL):
    base = base_url.rstrip("/")
    models: List[str] = []
    connected = False
    has_qwen3 = False
    error = None

    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            if provider == "ollama":
                r = await client.get(f"{base}/api/tags")
                if r.status_code == 200:
                    connected = True
                    data = r.json()
                    models = [m.get("name", "") for m in data.get("models", []) if m.get("name")]
                    has_qwen3 = any("qwen3" in m.lower() and "4b" in m.lower() for m in models)
            else:
                r = await client.get(f"{base}/models")
                if r.status_code == 200:
                    connected = True
                    data = r.json()
                    models = [m.get("id", "") for m in data.get("data", []) if m.get("id")]
                    has_qwen3 = any("qwen3" in m.lower() for m in models)
    except Exception as exc:
        error = str(exc)

    return {
        "connected": connected,
        "provider": provider,
        "base_url": base,
        "models": models,
        "has_qwen3_4b": has_qwen3,
        "recommended_model": DEFAULT_MODEL,
        "error": error,
    }


_TRIVIAL_PROMPTS = {"hi", "hello", "hey", "ok", "okay", "thanks", "thank you", "bye"}
_WEB_TRIGGER_WORDS = (
    "latest", "today", "todays", "today's", "current", "currently", "news",
    "weather", "temperature", "price", "rate", "dollar", "rupee", "usd", "inr",
    "exchange", "2025", "2026", "search", "look up", "lookup", "internet", "web",
    "datasheet", "release", "version", "score", "stock", "who is",
)


def _needs_web_search(query: str) -> bool:
    q = (query or "").strip().lower()
    if len(q) < 4 or q.rstrip("!.?") in _TRIVIAL_PROMPTS:
        return False
    return any(w in q for w in _WEB_TRIGGER_WORDS)


async def _live_fx_context(query: str) -> str:
    q = query.lower()
    if not any(w in q for w in ("dollar", "rupee", "usd", "inr", "rate", "exchange", "currency", "euro", "gbp")):
        return ""
    try:
        async with httpx.AsyncClient(timeout=4.0) as client:
            r = await client.get("https://open.er-api.com/v6/latest/USD")
            if r.status_code != 200:
                return ""
            data = r.json()
            rates = data.get("rates", {})
            updated = data.get("time_last_update_utc", "")
            picks = ["INR", "EUR", "GBP", "AED", "JPY", "CAD", "AUD"]
            lines = [f"1 USD = {rates[c]:.4f} {c}" for c in picks if c in rates]
            return f"Live Exchange Rates (Updated: {updated}, Source: open.er-api.com):\n" + "\n".join(lines)
    except Exception:
        return ""


async def _live_weather_context(query: str) -> str:
    q = query.lower()
    if not any(w in q for w in ("weather", "temperature", "forecast", "rain")):
        return ""
    try:
        # Extract city after 'in ' if present, else default to auto-location
        m = re.search(r"\bin\s+([a-zA-Z\s]{2,30})", query)
        city = m.group(1).strip().split()[0] if m else ""
        url = f"https://wttr.in/{city}?format=%l:+%C,+%t,+Humidity:+%h,+Wind:+%w"
        async with httpx.AsyncClient(timeout=4.0) as client:
            r = await client.get(url)
            if r.status_code == 200 and r.text.strip():
                return f"Live Weather (Source: wttr.in): {r.text.strip()}"
    except Exception:
        pass
    return ""


async def _web_search_ddg(query: str, max_results: int = 3) -> str:
    """Fetch live web search snippets from DuckDuckGo Lite without an API key."""
    q = (query or "").strip()
    if len(q) < 4 or q.lower().rstrip("!.?") in _TRIVIAL_PROMPTS:
        return ""
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        form = {"q": q}
        if any(w in q.lower() for w in ("latest", "today", "current", "news", "2026")):
            form["df"] = "m"
        async with httpx.AsyncClient(timeout=3.5, follow_redirects=True) as client:
            resp = await client.post(
                "https://lite.duckduckgo.com/lite/",
                data=form,
                headers=headers,
            )
            if resp.status_code != 200:
                return ""
        soup = BeautifulSoup(resp.text, "html.parser")
        links = soup.select("a.result-link")
        snippets = soup.select(".result-snippet")
        results = []
        for idx, link_el in enumerate(links[:max_results]):
            title = link_el.get_text(" ", strip=True)
            href = link_el.get("href", "")
            snippet = snippets[idx].get_text(" ", strip=True) if idx < len(snippets) else ""
            results.append(f"- {title} ({href}): {snippet}")
        return "\n".join(results)
    except Exception:
        return ""


async def _build_messages(req: ChatRequest) -> List[Dict[str, Any]]:
    last_user = next((m.content for m in reversed(req.messages) if m.role == "user"), "")
    is_live_query = _needs_web_search(last_user)
    web_parts: List[str] = []
    if is_live_query:
        fx = await _live_fx_context(last_user)
        wx = await _live_weather_context(last_user)
        if fx:
            web_parts.append(fx)
        if wx:
            web_parts.append(wx)
        if not fx and not wx:
            ddg = await _web_search_ddg(last_user)
            if ddg:
                web_parts.append("Live Web Search Results:\n" + ddg)

    msgs: List[Dict[str, Any]] = []
    sys_parts: List[str] = []
    if is_live_query:
        sys_parts.append(
            "Give a direct, straight, concise answer in the very first sentence using the live data below. "
            "Do NOT add textbook explanations, Core Concept sections, or visual-cards unless the user asks for them."
        )
    elif req.scientific_mode:
        sys_parts.append(SCIENTIFIC_SYSTEM_PROMPT)

    if web_parts:
        sys_parts.append("\n\n".join(web_parts))
    if not req.enable_thinking:
        sys_parts.append("/no_think")

    if sys_parts:
        msgs.append({"role": "system", "content": "\n\n".join(sys_parts)})

    # Keep only the most recent 6 turns to keep prompt evaluation fast on 4B
    for m in req.messages[-6:]:
        entry: Dict[str, Any] = {"role": m.role, "content": m.content}
        if m.images and req.provider == "ollama":
            # Ollama expects base64 strings without data:image/...;base64, prefix
            cleaned = []
            for img in m.images:
                if "," in img:
                    cleaned.append(img.split(",", 1)[1])
                else:
                    cleaned.append(img)
            entry["images"] = cleaned
        msgs.append(entry)
    return msgs


async def _stream_demo(req: ChatRequest) -> AsyncGenerator[str, None]:
    last_user = next((m.content for m in reversed(req.messages) if m.role == "user"), "")
    thinking, answer = match_demo_response(last_user)

    if req.enable_thinking and thinking:
        yield f"data: {json.dumps({'type': 'token', 'content': '<think>' + thinking + '</think>'})}\n\n"
        await _async_sleep(0.15)

    # Stream in realistic chunks
    chunk_size = 18
    for i in range(0, len(answer), chunk_size):
        chunk = answer[i : i + chunk_size]
        yield f"data: {json.dumps({'type': 'token', 'content': chunk})}\n\n"
        await _async_sleep(0.025)

    yield f"data: {json.dumps({'type': 'done'})}\n\n"


async def _async_sleep(seconds: float) -> None:
    import asyncio
    await asyncio.sleep(seconds)


async def _stream_ollama(req: ChatRequest) -> AsyncGenerator[str, None]:
    base = req.base_url.rstrip("/")
    built_messages = await _build_messages(req)
    payload = {
        "model": req.model,
        "messages": built_messages,
        "stream": True,
        "think": req.enable_thinking,
        "keep_alive": "15m",
        "options": {
            "temperature": req.temperature,
            "num_ctx": 3072,
            "num_predict": 1400,
            "top_k": 40,
            "top_p": 0.9,
            "repeat_penalty": 1.1,
        },
    }
    try:
        async with httpx.AsyncClient(timeout=None) as client:
            async with client.stream("POST", f"{base}/api/chat", json=payload) as resp:
                if resp.status_code != 200:
                    body = await resp.aread()
                    msg = body.decode("utf-8", errors="ignore")
                    yield f"data: {json.dumps({'type': 'error', 'content': f'Ollama error ({resp.status_code}): {msg}'})}\n\n"
                    return
                async for line in resp.aiter_lines():
                    if not line:
                        continue
                    try:
                        data = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    msg_obj = data.get("message", {})
                    content = msg_obj.get("content", "")
                    thinking = msg_obj.get("thinking", "")
                    if thinking:
                        yield f"data: {json.dumps({'type': 'thinking', 'content': thinking})}\n\n"
                    if content:
                        yield f"data: {json.dumps({'type': 'token', 'content': content})}\n\n"
                    if data.get("done"):
                        yield f"data: {json.dumps({'type': 'done'})}\n\n"
                        return
    except httpx.ConnectError:
        yield f"data: {json.dumps({'type': 'error', 'content': f'Cannot connect to Ollama at {base}. Make sure Ollama is running (`ollama serve`) and `ollama pull {req.model}` is installed, or switch to Demo Mode in the top bar.'})}\n\n"
    except Exception as exc:
        yield f"data: {json.dumps({'type': 'error', 'content': str(exc)})}\n\n"


async def _stream_openai_compat(req: ChatRequest) -> AsyncGenerator[str, None]:
    base = req.base_url.rstrip("/")
    built_messages = await _build_messages(req)
    payload = {
        "model": req.model,
        "messages": built_messages,
        "stream": True,
        "temperature": req.temperature,
    }
    try:
        async with httpx.AsyncClient(timeout=None) as client:
            async with client.stream("POST", f"{base}/chat/completions", json=payload) as resp:
                if resp.status_code != 200:
                    body = await resp.aread()
                    msg = body.decode("utf-8", errors="ignore")
                    yield f"data: {json.dumps({'type': 'error', 'content': f'Endpoint error ({resp.status_code}): {msg}'})}\n\n"
                    return
                async for line in resp.aiter_lines():
                    if not line or not line.startswith("data:"):
                        continue
                    raw = line[5:].strip()
                    if raw == "[DONE]":
                        yield f"data: {json.dumps({'type': 'done'})}\n\n"
                        return
                    try:
                        data = json.loads(raw)
                    except json.JSONDecodeError:
                        continue
                    choices = data.get("choices", [])
                    if not choices:
                        continue
                    delta = choices[0].get("delta", {})
                    content = delta.get("content", "")
                    reasoning = delta.get("reasoning_content", "")
                    if reasoning:
                        yield f"data: {json.dumps({'type': 'thinking', 'content': reasoning})}\n\n"
                    if content:
                        yield f"data: {json.dumps({'type': 'token', 'content': content})}\n\n"
    except httpx.ConnectError:
        yield f"data: {json.dumps({'type': 'error', 'content': f'Cannot connect to local OpenAI-compatible server at {base}.'})}\n\n"
    except Exception as exc:
        yield f"data: {json.dumps({'type': 'error', 'content': str(exc)})}\n\n"


@app.post("/api/chat")
async def chat_stream(req: ChatRequest):
    if req.provider == "demo":
        generator = _stream_demo(req)
    elif req.provider == "openai":
        generator = _stream_openai_compat(req)
    else:
        generator = _stream_ollama(req)

    return StreamingResponse(
        generator,
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
