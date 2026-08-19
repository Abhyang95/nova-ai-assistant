import requests
import uuid


BASE_URL = "http://localhost:8000"
CHAT_URL = f"{BASE_URL}/chat/"


def chat(message, conversation_id):

    response = requests.post(
        CHAT_URL,
        json={
            "message": message,
            "conversation_id": conversation_id,
        },
        timeout=120,
    )

    print("\nSTATUS:", response.status_code)

    data = response.json()

    print("NOVA:")
    print(data.get("answer"))

    print("\nMEMORY / TOOL EVENTS:")
    print(data.get("tool_events"))

    print("=" * 60)

    return data


# ============================================================
# TEST 7.1 — CONVERSATION MEMORY
# ============================================================

conversation_id = f"memory-test-{uuid.uuid4()}"

print("\nTEST 7.1 — CONVERSATION MEMORY")
print("=" * 60)

chat(
    "My favorite programming language is Python.",
    conversation_id,
)

chat(
    "What is my favorite programming language?",
    conversation_id,
)


# ============================================================
# TEST 7.2 — LONG-TERM MEMORY
# ============================================================

print("\nTEST 7.2 — LONG-TERM MEMORY")
print("=" * 60)

chat(
    "Remember that my favorite editor is VS Code.",
    conversation_id,
)


# New conversation ID
new_conversation_id = f"memory-test-{uuid.uuid4()}"

chat(
    "What is my favorite editor?",
    new_conversation_id,
)


# ============================================================
# TEST 7.3 — MEMORY EXTRACTION
# ============================================================

print("\nTEST 7.3 — MEMORY EXTRACTION")
print("=" * 60)

chat(
    "Please remember that I prefer building projects with FastAPI.",
    f"memory-extraction-{uuid.uuid4()}",
)


# ============================================================
# TEST 7.4 — VECTOR / SEMANTIC MEMORY
# ============================================================

print("\nTEST 7.4 — VECTOR MEMORY")
print("=" * 60)

chat(
    "What backend framework do I prefer for my projects?",
    f"vector-memory-{uuid.uuid4()}",
)