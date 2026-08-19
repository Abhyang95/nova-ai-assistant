from pydantic import BaseModel


class MemoryCreate(BaseModel):

    content: str

    memory_type: str = "general"

    importance: int = 1


class MemoryResponse(BaseModel):

    memory_id: str

    content: str

    memory_type: str

    importance: int

    created_at: object