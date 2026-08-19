import uuid

from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session

from app.database.database import get_db

from app.models import Memory

from app.schemas.memory_schema import (
    MemoryCreate,
    MemoryResponse,
)


router = APIRouter(
    prefix="/memory",
    tags=["Memory"],
)


# ============================================================
# GET ALL MEMORIES
# ============================================================

@router.get("/")
def get_memories(
    db: Session = Depends(get_db)
):

    memories = (
        db.query(Memory)
        .order_by(
            Memory.created_at.desc()
        )
        .all()
    )

    return [
        {
            "memory_id": memory.memory_id,
            "content": memory.content,
            "memory_type": memory.memory_type,
            "importance": memory.importance,
            "created_at": memory.created_at,
        }

        for memory in memories
    ]


# ============================================================
# CREATE MEMORY
# ============================================================

@router.post("/")
def create_memory(
    data: MemoryCreate,
    db: Session = Depends(get_db)
):

    memory = Memory(

        memory_id=str(
            uuid.uuid4()
        ),

        content=data.content,

        memory_type=data.memory_type,

        importance=data.importance,
    )

    db.add(memory)

    db.commit()

    db.refresh(memory)

    return {
        "memory_id": memory.memory_id,
        "content": memory.content,
        "memory_type": memory.memory_type,
        "importance": memory.importance,
        "created_at": memory.created_at,
    }


# ============================================================
# DELETE MEMORY
# ============================================================

@router.delete("/{memory_id}")
def delete_memory(
    memory_id: str,
    db: Session = Depends(get_db)
):

    memory = (
        db.query(Memory)
        .filter(
            Memory.memory_id == memory_id
        )
        .first()
    )

    if not memory:

        raise HTTPException(
            status_code=404,
            detail="Memory not found"
        )

    db.delete(memory)

    db.commit()

    return {
        "message": "Memory deleted successfully",
        "memory_id": memory_id,
    }




# ============================================================
# GET RELEVANT MEMORIES
# ============================================================

def get_relevant_memories(
    db: Session,
    message: str,
    limit: int = 5,
):
    """
    Retrieve memories that may be relevant
    to the current user message.
    """

    memories = (
        db.query(Memory)
        .order_by(
            Memory.importance.desc(),
            Memory.created_at.desc()
        )
        .limit(limit)
        .all()
    )

    return memories


# ============================================================
# FORMAT MEMORIES FOR GEMINI
# ============================================================

def format_memories(memories):

    if not memories:
        return "No stored memories."

    memory_text = ""

    for memory in memories:

        memory_text += (
            f"- {memory.content}\n"
        )

    return memory_text    