
import os
import secrets
from fastapi import FastAPI, Header, HTTPException
from openai import AsyncOpenAI
from pydantic import BaseModel

app = FastAPI(
    title="Clean APIs Gateway",
    version="1.0.0"
)

client = AsyncOpenAI(
    api_key=os.environ["CLEANAPIS_API_KEY"],
    base_url=os.getenv(
        "CLEANAPIS_BASE_URL",
        "https://cleanapis.com/v1"
    )
)

gateway_key = os.environ["GATEWAY_API_KEY"]

def authenticate(authorization):
    expected = f"Bearer {gateway_key}"
    if not secrets.compare_digest(
        authorization or "", expected
    ):
        raise HTTPException(
            status_code=401,
            detail="Unauthorized"
        )

class ChatRequest(BaseModel):
    model: str
    message: str

@app.get("/")
async def health():
    return {
        "status": "online",
        "service": "Clean APIs Gateway"
    }

@app.get("/models")
async def models(authorization: str = Header(default="")):
    authenticate(authorization)
    result = await client.models.list()
    return {"models": [m.id for m in result.data]}

@app.post("/chat")
async def chat(
    request: ChatRequest,
    authorization: str = Header(default="")
):
    authenticate(authorization)

    response = await client.chat.completions.create(
        model=request.model,
        messages=[
            {
                "role": "user",
                "content": request.message
            }
        ]
    )

    return {
        "model": response.model,
        "response": response.choices[0].message.content
    }
