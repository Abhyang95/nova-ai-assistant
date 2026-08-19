from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models import Conversation, Message


router = APIRouter(
    prefix="/history",
    tags=["History"],
)


# ============================================================
# GET ALL CONVERSATIONS
# ============================================================

@router.get("/")
def get_history(
    db: Session = Depends(get_db)
):

    conversations = (
        db.query(Conversation)
        .order_by(
            Conversation.updated_at.desc()
        )
        .all()
    )

    result = []

    for conversation in conversations:

        message_count = (
            db.query(Message)
            .filter(
                Message.conversation_id
                == conversation.conversation_id
            )
            .count()
        )

        result.append(
            {
                "conversation_id":
                    conversation.conversation_id,

                "title":
                    conversation.title,

                "created_at":
                    conversation.created_at,

                "updated_at":
                    conversation.updated_at,

                "message_count":
                    message_count,
            }
        )

    return result


# ============================================================
# GET SINGLE CONVERSATION
# ============================================================

@router.get("/{conversation_id}")
def get_conversation(
    conversation_id: str,
    db: Session = Depends(get_db)
):

    conversation = (
        db.query(Conversation)
        .filter(
            Conversation.conversation_id
            == conversation_id
        )
        .first()
    )

    if not conversation:

        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    messages = (
        db.query(Message)
        .filter(
            Message.conversation_id
            == conversation_id
        )
        .order_by(
            Message.created_at.asc()
        )
        .all()
    )

    return {
        "conversation_id":
            conversation.conversation_id,

        "title":
            conversation.title,

        "messages": [
            {
                "id": message.id,
                "role": message.role,
                "content": message.content,
                "created_at": message.created_at,
            }

            for message in messages
        ]
    }


# ============================================================
# DELETE CONVERSATION
# ============================================================

@router.delete("/{conversation_id}")
def delete_conversation(
    conversation_id: str,
    db: Session = Depends(get_db)
):

    conversation = (
        db.query(Conversation)
        .filter(
            Conversation.conversation_id
            == conversation_id
        )
        .first()
    )

    if not conversation:

        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    # --------------------------------------------------------
    # DELETE ALL MESSAGES
    # --------------------------------------------------------

    db.query(Message).filter(
        Message.conversation_id
        == conversation_id
    ).delete(
        synchronize_session=False
    )

    # --------------------------------------------------------
    # DELETE CONVERSATION
    # --------------------------------------------------------

    db.delete(conversation)

    db.commit()

    return {
        "message":
            "Conversation deleted successfully",

        "conversation_id":
            conversation_id,
    }