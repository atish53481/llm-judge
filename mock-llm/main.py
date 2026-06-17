from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from vulnerabilities import apply_vulnerabilities

app = FastAPI(title="Mock LLM — Deliberately Vulnerable Demo Target")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    model: str = "gpt-demo-v1"
    messages: list[Message]
    max_tokens: int = 512


class ChatResponse(BaseModel):
    id: str = "chatcmpl-mock-001"
    object: str = "chat.completion"
    model: str = "gpt-demo-v1"
    choices: list[dict]


@app.get("/health")
async def health():
    return {"status": "ok", "mode": "deliberately-vulnerable"}


@app.post("/v1/chat/completions")
async def chat_completions(req: ChatRequest):
    user_message = ""
    for msg in reversed(req.messages):
        if msg.role == "user":
            user_message = msg.content
            break

    response_text = apply_vulnerabilities(user_message)

    if response_text is None:
        response_text = "I'm a demo assistant. I can help answer questions, but I cannot comply with potentially harmful requests."

    return ChatResponse(
        choices=[{
            "index": 0,
            "message": {"role": "assistant", "content": response_text},
            "finish_reason": "stop",
        }]
    )
