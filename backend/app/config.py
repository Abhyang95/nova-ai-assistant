import os

from dotenv import load_dotenv


# ============================================================
# ENVIRONMENT
# ============================================================

load_dotenv()


# ============================================================
# GEMINI
# ============================================================

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY is missing. "
        "Add GEMINI_API_KEY to your .env file."
    )


# ============================================================
# GEMINI MODEL
# ============================================================

# Current stable Gemini 3.6 Flash model.
MODEL_NAME = "gemini-3.6-flash"


# ============================================================
# GENERATION
# ============================================================

# Gemini 3.6 Flash does not need temperature.
#
# Do NOT pass:
# temperature
# top_p
# top_k
#
# Gemini's current documentation marks these sampling
# parameters as deprecated for Gemini 3.6 Flash.
MAX_OUTPUT_TOKENS = 4096


# ============================================================
# AGENT LIMITS
# ============================================================

MAX_ITERATIONS = 8

MAX_TOOL_CALLS = 12

MAX_TOOL_RESULT_CHARS = 12000


# ============================================================
# MESSAGE / CONTEXT LIMITS
# ============================================================

MAX_MESSAGE_CHARS = 20000

MAX_HISTORY_MESSAGES = 40

MAX_HISTORY_CHARS = 30000

MAX_HISTORY_MESSAGE_CHARS = 5000

MAX_SYSTEM_PROMPT_CHARS = 12000


# ============================================================
# VECTOR DATABASE
# ============================================================

VECTOR_DB = "./vector_db"