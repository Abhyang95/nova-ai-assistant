from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.sql import func

from app.schemas.chat_schema import (
    ChatRequest,
    ChatResponse,
)

from app.services.gemini_service import (
    generate_chat_response,
)

from app.services.memory_service import (
    create_memory,
    get_relevant_memories,
    format_memories,
)

from app.services.memory_extractor import (
    extract_memory,
)

from app.database.database import (
    get_db,
)

from app.models import (
    Conversation,
    Message,
)


# ============================================================
# ROUTER
# ============================================================

router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)


# ============================================================
# CONVERSATION TITLE
# ============================================================

def generate_conversation_title(
    message: str,
) -> str:

    title = (
        message.strip()
        if message
        else ""
    )

    title = " ".join(
        title.split()
    )

    if len(title) > 50:

        title = (
            title[:50].rstrip()
            + "..."
        )

    return (
        title
        or "New Chat"
    )


# ============================================================
# CHAT
# ============================================================

@router.post(
    "/",
    response_model=ChatResponse,
)
def chat(
    data: ChatRequest,
    db: Session = Depends(get_db),
):

    # ========================================================
    # VALIDATE MESSAGE
    # ========================================================

    message = (
        data.message.strip()
        if data.message
        else ""
    )

    if not message:

        return {
            "answer": "Please enter a message.",
            "conversation_id": data.conversation_id,
            "tool_events": [],
        }

    if len(message) > 20000:

        raise HTTPException(
            status_code=413,
            detail=(
                "Message is too long. "
                "Please keep it under 20,000 characters."
            ),
        )

    conversation_id = (
        data.conversation_id
    )

    # ========================================================
    # FIND CONVERSATION
    # ========================================================

    conversation = (
        db.query(Conversation)
        .filter(
            Conversation.conversation_id
            == conversation_id
        )
        .first()
    )

    # ========================================================
    # CREATE CONVERSATION
    # ========================================================

    if not conversation:

        conversation = Conversation(
            conversation_id=conversation_id,
            title=generate_conversation_title(
                message
            ),
        )

        db.add(
            conversation
        )

        db.commit()

        db.refresh(
            conversation
        )

    # ========================================================
    # UPDATE NEW CHAT TITLE
    # ========================================================

    elif conversation.title == "New Chat":

        conversation.title = (
            generate_conversation_title(
                message
            )
        )

        db.commit()

    # ========================================================
    # LOAD PREVIOUS MESSAGES
    # ========================================================

    previous_messages = (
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

    # ========================================================
    # BUILD CONVERSATION HISTORY
    #
    # Limit before sending to Gemini.
    # ========================================================

    MAX_HISTORY_MESSAGES = 40

    previous_messages = previous_messages[
        -MAX_HISTORY_MESSAGES:
    ]

    conversation_history = []

    for previous_message in previous_messages:

        role = (
            previous_message.role
        )

        if role == "assistant":

            role = "model"

        if role not in {
            "user",
            "model",
        }:

            continue

        content = (
            previous_message.content
            or ""
        )

        if not content:

            continue

        conversation_history.append(
            {
                "role": role,
                "content": content,
            }
        )

    # ========================================================
    # GET RELEVANT LONG-TERM MEMORIES
    # ========================================================

    try:

        memories = get_relevant_memories(
            db=db,
            message=message,
            limit=5,
        )

    except Exception as error:

        print(
            "Memory retrieval error:",
            repr(error),
        )

        memories = []

    # ========================================================
    # MEMORY DEBUG
    # ========================================================

    print(
        "================================"
    )

    print(
        "RETRIEVED MEMORIES:",
        len(memories),
    )

    for memory in memories:

        print(
            f"[{memory.memory_type}] "
            f"{memory.content}"
        )

    print(
        "================================"
    )

    # ========================================================
    # FORMAT MEMORY
    # ========================================================

    try:

        memory_context = format_memories(
            memories
        )

    except Exception as error:

        print(
            "Memory formatting error:",
            repr(error),
        )

        memory_context = (
            "No relevant stored memories."
        )

    # ========================================================
    # GENERATE NOVA RESPONSE
    # ========================================================

    tool_events = []

    answer = generate_chat_response(
        message=message,
        conversation=conversation_history,
        memories=memory_context,
        tool_events=tool_events,
    )

    # ========================================================
    # DETERMINE FAILURE
    # ========================================================

    ai_failed = (
        isinstance(
            answer,
            str,
        )
        and (
            answer.startswith(
                "Nova encountered"
            )
            or answer.startswith(
                "Nova did not"
            )
            or answer.startswith(
                "Nova reached"
            )
        )
    )

    # ========================================================
    # SAVE USER MESSAGE
    # ========================================================

    user_message = Message(
        conversation_id=conversation_id,
        role="user",
        content=message,
    )

    db.add(
        user_message
    )

    # ========================================================
    # AUTOMATIC MEMORY EXTRACTION
    #
    # Only run when the AI response succeeded.
    # The extractor itself has a fast prefilter.
    # ========================================================

    if not ai_failed:

        try:

            memory_data = extract_memory(
                message
            )

            if (
                memory_data
                and memory_data.get(
                    "should_remember",
                    False,
                )
            ):

                memory_content = (
                    str(
                        memory_data.get(
                            "memory",
                            "",
                        )
                    )
                    .strip()
                )

                memory_type = (
                    str(
                        memory_data.get(
                            "memory_type",
                            "general",
                        )
                    )
                    .strip()
                    .lower()
                )

                try:

                    importance = int(
                        memory_data.get(
                            "importance",
                            1,
                        )
                    )

                except (
                    TypeError,
                    ValueError,
                ):

                    importance = 1

                importance = max(
                    1,
                    min(
                        importance,
                        5,
                    ),
                )

                if (
                    memory_content
                    and len(memory_content)
                    <= 500
                ):

                    saved_memory = (
                        create_memory(
                            db=db,
                            content=memory_content,
                            memory_type=memory_type,
                            importance=importance,
                        )
                    )

                    if saved_memory:

                        print(
                            "MEMORY SAVED:",
                            saved_memory.content,
                        )

        except Exception as error:

            print(
                "Memory extraction error:",
                repr(error),
            )

    # ========================================================
    # SAVE ASSISTANT MESSAGE
    # ========================================================

    assistant_message = Message(
        conversation_id=conversation_id,
        role="assistant",
        content=answer,
    )

    db.add(
        assistant_message
    )

    # ========================================================
    # UPDATE CONVERSATION
    # ========================================================

    conversation.updated_at = func.now()

    db.add(
        conversation
    )

    # ========================================================
    # COMMIT
    # ========================================================

    try:

        db.commit()

    except Exception:

        db.rollback()

        raise

    # ========================================================
    # RESPONSE
    # ========================================================

    return {
        "answer": answer,
        "conversation_id": conversation_id,
        "tool_events": tool_events,
    }