from typing import Any

from pydantic import BaseModel, Field


# ============================================================
# CHAT REQUEST
# ============================================================

class ChatRequest(BaseModel):

    message: str = Field(
        ...,
        min_length=1,
        max_length=10000,
    )

    conversation_id: str = Field(
        ...,
        min_length=1,
        max_length=200,
    )


# ============================================================
# CHAT RESPONSE
# ============================================================

class ChatResponse(BaseModel):

    answer: str

    conversation_id: str

    tool_events: list[
        dict[str, Any]
    ] = Field(
        default_factory=list
    )