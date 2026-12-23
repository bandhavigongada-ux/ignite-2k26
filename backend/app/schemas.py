from pydantic import BaseModel
from typing import Optional

class AskRequest(BaseModel):
    question: str

class HealthResponse(BaseModel):
    status: str
    app: str
    ollama_configured: bool
