from pydantic import BaseModel, Field
from typing import Optional

class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1, max_length=12000)

class Source(BaseModel):
    filename: str
    page: int
    excerpt: str

class ChatResponse(BaseModel):
    answer: str
    sources: list[Source] = []
    tool_used: Optional[str] = None
    elapsed_ms: float
