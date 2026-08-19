import uuid

from sqlalchemy.orm import Session

from app.models import Memory


# ============================================================
# NORMALIZE WORDS
# ============================================================

def _normalize_words(
    text: str,
) -> set:

    if not text:
        return set()

    return {
        word.strip(
            ".,!?;:()[]{}\"'"
        ).lower()
        for word in text.split()
        if word.strip(
            ".,!?;:()[]{}\"'"
        )
    }


# ============================================================
# NORMALIZE MEMORY TEXT
#
# Used specifically for duplicate detection.
# ============================================================

def _normalize_memory_text(
    text: str,
) -> str:

    if not text:
        return ""

    return " ".join(
        str(text)
        .strip()
        .lower()
        .split()
    )


# ============================================================
# FIND SIMILAR MEMORY
# ============================================================

def find_similar_memory(
    db: Session,
    content: str,
    memory_type: str = "general",
):

    memories = (
        db.query(Memory)
        .filter(
            Memory.memory_type
            == memory_type
        )
        .all()
    )

    if not memories:

        return None

    new_words = _normalize_words(
        content
    )

    if not new_words:

        return None

    best_memory = None
    best_score = 0.0

    for memory in memories:

        existing_words = (
            _normalize_words(
                memory.content
            )
        )

        if not existing_words:

            continue

        common_words = (
            new_words.intersection(
                existing_words
            )
        )

        union_words = (
            new_words.union(
                existing_words
            )
        )

        if not union_words:

            continue

        score = (
            len(common_words)
            / len(union_words)
        )

        if score > best_score:

            best_score = score
            best_memory = memory

    # ========================================================
    # SIMILARITY THRESHOLD
    # ========================================================

    if best_score >= 0.30:

        return best_memory

    return None


# ============================================================
# CREATE OR UPDATE MEMORY
# ============================================================

def create_memory(
    db: Session,
    content: str,
    memory_type: str = "general",
    importance: int = 1,
):

    # ========================================================
    # CLEAN CONTENT
    # ========================================================

    content = (
        content.strip()
        if content
        else ""
    )

    if not content:

        return None


    # ========================================================
    # NORMALIZE MEMORY TYPE
    # ========================================================

    memory_type = (
        memory_type.strip().lower()
        if memory_type
        else "general"
    )

    if not memory_type:

        memory_type = "general"


    # ========================================================
    # VALIDATE IMPORTANCE
    # ========================================================

    try:

        importance = int(
            importance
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


    # ========================================================
    # NORMALIZED CONTENT
    # ========================================================

    normalized_content = (
        _normalize_memory_text(
            content
        )
    )

    if not normalized_content:

        return None


    # ========================================================
    # 8.4 DUPLICATE MEMORY PREVENTION
    # ========================================================

    existing_memories = (
        db.query(Memory)
        .all()
    )


    for existing_memory in existing_memories:

        existing_content = (
            existing_memory.content
            or ""
        )

        existing_normalized = (
            _normalize_memory_text(
                existing_content
            )
        )


        # ====================================================
        # EXACT NORMALIZED DUPLICATE
        # ====================================================

        if (
            existing_normalized
            == normalized_content
        ):

            changed = False


            # ------------------------------------------------
            # Upgrade importance if necessary
            # ------------------------------------------------

            if (
                importance
                > existing_memory.importance
            ):

                existing_memory.importance = (
                    importance
                )

                changed = True


            # ------------------------------------------------
            # Correct memory type
            # ------------------------------------------------

            if (
                memory_type
                != existing_memory.memory_type
            ):

                existing_memory.memory_type = (
                    memory_type
                )

                changed = True


            if changed:

                db.commit()

                db.refresh(
                    existing_memory
                )


            print(
                "================================"
            )

            print(
                "DUPLICATE MEMORY PREVENTED"
            )

            print(
                "Existing:",
                existing_memory.content,
            )

            print(
                "New:",
                content,
            )

            print(
                "================================"
            )


            return existing_memory


    # ========================================================
    # SIMILAR MEMORY CHECK
    # ========================================================

    similar_memory = (
        find_similar_memory(
            db=db,
            content=content,
            memory_type=memory_type,
        )
    )


    if similar_memory:

        similar_memory.content = (
            content
        )


        if (
            importance
            > similar_memory.importance
        ):

            similar_memory.importance = (
                importance
            )


        db.commit()

        db.refresh(
            similar_memory
        )


        print(
            "================================"
        )

        print(
            "SIMILAR MEMORY UPDATED"
        )

        print(
            "Memory:",
            similar_memory.content,
        )

        print(
            "================================"
        )


        return similar_memory


    # ========================================================
    # CREATE NEW MEMORY
    # ========================================================

    memory = Memory(
        memory_id=str(
            uuid.uuid4()
        ),
        content=content,
        memory_type=memory_type,
        importance=importance,
    )


    db.add(
        memory
    )

    db.commit()

    db.refresh(
        memory
    )


    print(
        "================================"
    )

    print(
        "NEW MEMORY SAVED"
    )

    print(
        "Content:",
        memory.content,
    )

    print(
        "Type:",
        memory.memory_type,
    )

    print(
        "Importance:",
        memory.importance,
    )

    print(
        "================================"
    )


    return memory


# ============================================================
# 8.5 MEMORY RELEVANCE FILTERING
# ============================================================

def get_relevant_memories(
    db: Session,
    message: str,
    limit: int = 5,
):

    # ========================================================
    # VALIDATE INPUT
    # ========================================================

    if not message or not message.strip():

        return []


    # ========================================================
    # LIMIT RESULT COUNT
    # ========================================================

    try:

        limit = int(
            limit
        )

    except (
        TypeError,
        ValueError,
    ):

        limit = 5


    limit = max(
        1,
        min(
            limit,
            5,
        ),
    )


    # ========================================================
    # GET MEMORIES
    # ========================================================

    memories = (
        db.query(Memory)
        .order_by(
            Memory.importance.desc(),
            Memory.updated_at.desc(),
        )
        .all()
    )


    if not memories:

        return []


    # ========================================================
    # NORMALIZE USER QUERY
    # ========================================================

    query_words = (
        _normalize_words(
            message
        )
    )


    if not query_words:

        return []


    # ========================================================
    # STOP WORDS
    #
    # These words are too generic to determine relevance.
    # ========================================================

    stop_words = {
        "the",
        "a",
        "an",
        "is",
        "are",
        "am",
        "was",
        "were",
        "be",
        "been",
        "being",
        "i",
        "me",
        "my",
        "mine",
        "you",
        "your",
        "we",
        "our",
        "and",
        "or",
        "but",
        "to",
        "of",
        "in",
        "on",
        "for",
        "with",
        "this",
        "that",
        "it",
        "do",
        "does",
        "did",
        "can",
        "could",
        "would",
        "should",
        "have",
        "has",
        "had",
    }


    # Remove generic words.
    meaningful_query_words = (
        query_words
        - stop_words
    )


    # If everything was a stop word,
    # don't retrieve memories.
    if not meaningful_query_words:

        return []


    # ========================================================
    # CALCULATE MEMORY RELEVANCE
    # ========================================================

    relevant = []


    for memory in memories:

        memory_words = (
            _normalize_words(
                memory.content
            )
        )


        if not memory_words:

            continue


        meaningful_memory_words = (
            memory_words
            - stop_words
        )


        if not meaningful_memory_words:

            continue


        # ====================================================
        # COMMON WORDS
        # ====================================================

        overlap = (
            meaningful_query_words
            .intersection(
                meaningful_memory_words
            )
        )


        if not overlap:

            continue


        # ====================================================
        # QUERY COVERAGE
        #
        # How much of the meaningful user query
        # appears in the memory?
        # ====================================================

        query_coverage = (
            len(overlap)
            / len(
                meaningful_query_words
            )
        )


        # ====================================================
        # MEMORY COVERAGE
        #
        # How much of the memory is related to
        # the user's current query?
        # ====================================================

        memory_coverage = (
            len(overlap)
            / len(
                meaningful_memory_words
            )
        )


        # ====================================================
        # COMBINED RELEVANCE SCORE
        #
        # Query coverage is weighted more heavily
        # because the user's current question matters most.
        # ====================================================

        relevance_score = (
            query_coverage * 0.70
            + memory_coverage * 0.30
        )


        # ====================================================
        # IMPORTANCE BOOST
        #
        # Importance helps rank memories but should
        # NOT make an unrelated memory relevant.
        # ====================================================

        importance_boost = (
            memory.importance
            * 0.02
        )


        final_score = (
            relevance_score
            + importance_boost
        )


        # ====================================================
        # RELEVANCE THRESHOLD
        #
        # Memory must have meaningful overlap.
        # ====================================================

        if final_score >= 0.25:

            relevant.append(
                (
                    final_score,
                    memory,
                )
            )


    # ========================================================
    # SORT BY RELEVANCE
    # ========================================================

    relevant.sort(
        key=lambda item: item[0],
        reverse=True,
    )


    # ========================================================
    # DEBUG
    # ========================================================

    print(
        "================================"
    )

    print(
        "MEMORY RELEVANCE FILTER"
    )

    print(
        "Query:",
        message,
    )

    print(
        "Meaningful words:",
        meaningful_query_words,
    )

    print(
        "Relevant memories:",
        len(relevant),
    )

    for score, memory in relevant[:limit]:

        print(
            f"Score: {score:.3f} | "
            f"Memory: {memory.content}"
        )

    print(
        "================================"
    )


    # ========================================================
    # RETURN TOP MEMORIES
    # ========================================================

    return [
        memory
        for score, memory
        in relevant[:limit]
    ]


# ============================================================
# FORMAT MEMORIES
# ============================================================

def format_memories(
    memories,
):

    if not memories:

        return (
            "No relevant stored memories."
        )


    formatted = []


    for memory in memories:

        formatted.append(
            f"- [{memory.memory_type}] "
            f"{memory.content}"
        )


    return "\n".join(
        formatted
    )


# ============================================================
# GET ALL MEMORIES
# ============================================================

def get_all_memories(
    db: Session,
):

    return (
        db.query(Memory)
        .order_by(
            Memory.updated_at.desc()
        )
        .all()
    )


# ============================================================
# GET MEMORY BY ID
# ============================================================

def get_memory_by_id(
    db: Session,
    memory_id: str,
):

    return (
        db.query(Memory)
        .filter(
            Memory.memory_id
            == memory_id
        )
        .first()
    )


# ============================================================
# DELETE MEMORY
# ============================================================

def delete_memory(
    db: Session,
    memory_id: str,
):

    memory = (
        db.query(Memory)
        .filter(
            Memory.memory_id
            == memory_id
        )
        .first()
    )


    if not memory:

        return False


    db.delete(
        memory
    )

    db.commit()


    return True