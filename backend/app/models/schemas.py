from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
)

from sqlalchemy.sql import func

from app.database.database import Base


# ============================================================
# CONVERSATION
# ============================================================

class Conversation(Base):

    __tablename__ = "conversations"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    conversation_id = Column(
        String,
        unique=True,
        index=True,
        nullable=False
    )

    title = Column(
        String,
        default="New Chat"
    )

    created_at = Column(
        DateTime,
        server_default=func.now()
    )

    updated_at = Column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now()
    )


# ============================================================
# MESSAGE
# ============================================================

class Message(Base):

    __tablename__ = "messages"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    conversation_id = Column(
        String,
        nullable=False,
        index=True
    )

    role = Column(
        String,
        nullable=False
    )

    content = Column(
        Text,
        nullable=False
    )

    created_at = Column(
        DateTime,
        server_default=func.now()
    )


# ============================================================
# LONG-TERM MEMORY
# ============================================================

class Memory(Base):

    __tablename__ = "memories"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    memory_id = Column(
        String,
        unique=True,
        index=True,
        nullable=False
    )

    content = Column(
        Text,
        nullable=False
    )

    memory_type = Column(
        String,
        nullable=False,
        default="general"
    )

    importance = Column(
        Integer,
        default=1
    )

    created_at = Column(
        DateTime,
        server_default=func.now()
    )

    updated_at = Column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now()
    )