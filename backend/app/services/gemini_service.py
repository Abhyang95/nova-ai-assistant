import json
import re
import time
import inspect
from typing import Any

from google import genai
from google.genai import errors, types

from app.config import (
    GEMINI_API_KEY,
    MODEL_NAME,
    MAX_OUTPUT_TOKENS,
    MAX_ITERATIONS,
    MAX_TOOL_CALLS,
    MAX_TOOL_RESULT_CHARS,
    MAX_MESSAGE_CHARS,
    MAX_HISTORY_MESSAGES,
    MAX_HISTORY_CHARS,
    MAX_HISTORY_MESSAGE_CHARS,
    MAX_SYSTEM_PROMPT_CHARS,
)

from app.prompts.system_prompt import build_system_prompt

from app.tools.registry import (
    TOOL_DECLARATIONS,
    TOOL_FUNCTIONS,
)


# ============================================================
# GEMINI CLIENT
# ============================================================

client = genai.Client(
    api_key=GEMINI_API_KEY
)


# ============================================================
# TOOL CONFIGURATION
# ============================================================

tool_config = types.Tool(
    function_declarations=TOOL_DECLARATIONS
)


# ============================================================
# GENERATION CONFIGURATION
# ============================================================
#
# Gemini 3.x:
# - Do not send temperature/top_p/top_k unless explicitly
#   supported by your selected model.
#
# Function calling is enabled through the tool configuration.
# ============================================================

config = types.GenerateContentConfig(
    tools=[tool_config],
    max_output_tokens=MAX_OUTPUT_TOKENS,
)


# ============================================================
# RETRY CONFIGURATION
# ============================================================

MAX_GEMINI_RETRIES = 3

GEMINI_RETRY_DELAYS = [
    1,
    2,
    4,
]


# ============================================================
# SAFE JSON SERIALIZATION
# ============================================================

def safe_json_dumps(
    value: Any,
) -> str:

    try:

        return json.dumps(
            value,
            ensure_ascii=False,
            default=str,
        )

    except Exception:

        return str(value)


# ============================================================
# LIMIT TOOL RESULT
# ============================================================

def limit_tool_result(
    result: Any,
):

    serialized = safe_json_dumps(
        result
    )

    if len(serialized) <= MAX_TOOL_RESULT_CHARS:

        return result

    print(
        "WARNING: Tool result exceeded "
        f"{MAX_TOOL_RESULT_CHARS} characters."
    )

    return {
        "success": False,
        "error": (
            "Tool result was too large "
            "and was truncated."
        ),
        "partial_result": (
            serialized[:MAX_TOOL_RESULT_CHARS]
        ),
    }


# ============================================================
# TOOL NAME VALIDATION
# ============================================================

def is_valid_tool(
    name: str,
) -> bool:

    return (
        isinstance(name, str)
        and name in TOOL_FUNCTIONS
    )


# ============================================================
# TOOL ARGUMENT VALIDATION
# ============================================================

def validate_tool_arguments(
    name: str,
    arguments: Any,
):

    if arguments is None:

        return {}

    if not isinstance(
        arguments,
        dict,
    ):

        return {
            "error": (
                "Tool arguments must "
                "be a JSON object."
            )
        }


    # ========================================================
    # CALCULATOR
    # ========================================================

    if name == "calculate":

        expression = arguments.get(
            "expression"
        )

        if not isinstance(
            expression,
            str,
        ):

            return {
                "error": (
                    "calculate requires "
                    "a string expression."
                )
            }

        expression = expression.strip()

        if not expression:

            return {
                "error": (
                    "Calculation expression "
                    "cannot be empty."
                )
            }

        if len(expression) > 1000:

            return {
                "error": (
                    "Calculation expression "
                    "is too long."
                )
            }

        return {
            "expression": expression
        }


    # ========================================================
    # WEB SEARCH
    # ========================================================

    if name == "web_search":

        query = arguments.get(
            "query"
        )

        if not isinstance(
            query,
            str,
        ):

            return {
                "error": (
                    "web_search requires "
                    "a string query."
                )
            }

        query = query.strip()

        if not query:

            return {
                "error": (
                    "Search query cannot "
                    "be empty."
                )
            }

        if len(query) > 1000:

            return {
                "error": (
                    "Search query is too long."
                )
            }

        max_results = arguments.get(
            "max_results",
            5,
        )

        try:

            max_results = int(
                max_results
            )

        except (
            TypeError,
            ValueError,
        ):

            max_results = 5

        max_results = max(
            1,
            min(
                max_results,
                10,
            ),
        )

        return {
            "query": query,
            "max_results": max_results,
        }


    # ========================================================
    # WEATHER
    # ========================================================

    if name == "get_weather":

        location = arguments.get(
            "location"
        )

        if not isinstance(
            location,
            str,
        ):

            return {
                "error": (
                    "get_weather requires "
                    "a location."
                )
            }

        location = location.strip()

        if not location:

            return {
                "error": (
                    "Weather location "
                    "cannot be empty."
                )
            }

        if len(location) > 200:

            return {
                "error": (
                    "Weather location "
                    "is too long."
                )
            }

        return {
            "location": location
        }


    # ========================================================
    # PYTHON ANALYSIS
    # ========================================================

    if name == "python_analysis":

        expression = arguments.get(
            "expression"
        )

        if not isinstance(
            expression,
            str,
        ):

            return {
                "error": (
                    "python_analysis requires "
                    "a string expression."
                )
            }

        expression = expression.strip()

        if not expression:

            return {
                "error": (
                    "Python analysis expression "
                    "cannot be empty."
                )
            }

        if len(expression) > 1000:

            return {
                "error": (
                    "Python analysis expression "
                    "is too long."
                )
            }

        return {
            "expression": expression
        }


    # ========================================================
    # API REQUEST
    # ========================================================

    if name == "api_request":

        url = arguments.get(
            "url"
        )

        if not isinstance(
            url,
            str,
        ):

            return {
                "error": (
                    "api_request requires "
                    "a URL."
                )
            }

        url = url.strip()

        if not url:

            return {
                "error": (
                    "API URL cannot "
                    "be empty."
                )
            }

        if len(url) > 2000:

            return {
                "error": (
                    "API URL is too long."
                )
            }

        method = arguments.get(
            "method",
            "GET",
        )

        if not isinstance(
            method,
            str,
        ):

            method = "GET"

        method = method.upper()

        if method not in {
            "GET",
            "POST",
        }:

            return {
                "error": (
                    "Only GET and POST "
                    "API methods are allowed."
                )
            }

        params = arguments.get(
            "params"
        )

        body = arguments.get(
            "body"
        )

        if (
            params is not None
            and not isinstance(
                params,
                dict,
            )
        ):

            return {
                "error": (
                    "API params must "
                    "be an object."
                )
            }

        if (
            body is not None
            and not isinstance(
                body,
                dict,
            )
        ):

            return {
                "error": (
                    "API body must "
                    "be an object."
                )
            }

        return {
            "url": url,
            "method": method,
            "params": params or {},
            "body": body or {},
        }


    # ========================================================
    # UNKNOWN TOOL
    # ========================================================

    return {
        "error": f"Unknown tool: {name}"
    }


# ============================================================
# TOOL EXECUTION
# ============================================================

def execute_tool(
    name: str,
    arguments: dict,
):

    print()
    print("================================")
    print("TOOL EXECUTION")
    print("TOOL:", name)
    print("ARGUMENTS:", arguments)
    print("================================")

    if not is_valid_tool(name):

        return {
            "success": False,
            "error": f"Unknown tool: {name}",
        }

    validated_arguments = (
        validate_tool_arguments(
            name,
            arguments,
        )
    )

    if (
        isinstance(
            validated_arguments,
            dict,
        )
        and "error" in validated_arguments
    ):

        result = {
            "success": False,
            "error": (
                validated_arguments[
                    "error"
                ]
            ),
        }

        print(
            "ARGUMENT VALIDATION ERROR:",
            result,
        )

        return result

    function = TOOL_FUNCTIONS.get(
        name
    )

    if not function:

        return {
            "success": False,
            "error": (
                f"Tool function not found: {name}"
            ),
        }

    try:

        result = function(
            **validated_arguments
        )

        result = limit_tool_result(
            result
        )

        print(
            "TOOL RESULT SUCCESS:",
            (
                result.get(
                    "success",
                    True,
                )
                if isinstance(
                    result,
                    dict,
                )
                else True
            ),
        )

        print(
            "FUNCTION RESPONSE:",
            result,
        )

        return result

    except Exception as error:

        print(
            "TOOL EXECUTION ERROR:",
            repr(error),
        )

        return {
            "success": False,
            "error": (
                f"{type(error).__name__}: "
                f"{str(error)}"
            ),
        }


# ============================================================
# CONTEXT PROTECTION
# ============================================================

def trim_text(
    text: str,
    max_chars: int,
) -> str:

    if not text:

        return ""

    text = str(text)

    if len(text) <= max_chars:

        return text

    return (
        text[:max_chars]
        + "\n\n[Context truncated]"
    )


def protect_conversation_context(
    conversation: list,
):

    if not isinstance(
        conversation,
        list,
    ):

        return []

    conversation = conversation[
        -MAX_HISTORY_MESSAGES:
    ]

    protected_history = []

    for item in conversation:

        if not isinstance(
            item,
            dict,
        ):

            continue

        role = item.get(
            "role",
            "user",
        )

        content = item.get(
            "content",
            "",
        )

        if not content:

            continue

        if role == "assistant":

            role = "model"

        if role not in {
            "user",
            "model",
        }:

            role = "user"

        content = trim_text(
            str(content),
            MAX_HISTORY_MESSAGE_CHARS,
        )

        protected_history.append(
            {
                "role": role,
                "content": content,
            }
        )

    final_history = []

    total_chars = 0

    for item in reversed(
        protected_history
    ):

        content_length = len(
            item["content"]
        )

        separator_cost = 50

        if (
            total_chars
            + content_length
            + separator_cost
            > MAX_HISTORY_CHARS
        ):

            break

        final_history.append(
            item
        )

        total_chars += (
            content_length
            + separator_cost
        )

    final_history.reverse()

    return final_history


# ============================================================
# BUILD HISTORY
# ============================================================

def build_history(
    conversation: list,
):

    history = []

    protected_conversation = (
        protect_conversation_context(
            conversation
        )
    )

    for item in protected_conversation:

        role = item.get(
            "role",
            "user",
        )

        content = item.get(
            "content",
            "",
        )

        if not content:

            continue

        history.append(
            types.Content(
                role=role,
                parts=[
                    types.Part.from_text(
                        text=str(content)
                    )
                ],
            )
        )

    return history


# ============================================================
# SAFE RESPONSE TEXT
# ============================================================

def get_response_text(
    response,
):

    try:

        if response.text:

            return response.text.strip()

    except Exception:

        pass

    return ""


# ============================================================
# FINAL RESPONSE CLEANER
# ============================================================

def clean_final_response(
    text: str,
) -> str:

    if not text:

        return ""

    text = str(text).strip()

    text = re.sub(
        r"\*\*(.*?)\*\*",
        r"\1",
        text,
        flags=re.DOTALL,
    )

    text = re.sub(
        r"(?<!\*)\*([^*\n]+)\*(?!\*)",
        r"\1",
        text,
    )

    text = re.sub(
        r"```(?:json|text|javascript|python)?",
        "",
        text,
        flags=re.IGNORECASE,
    )

    text = text.replace(
        "```",
        "",
    )

    text = re.sub(
        r"^\s*#{1,6}\s*",
        "",
        text,
        flags=re.MULTILINE,
    )

    text = re.sub(
        r"\n{3,}",
        "\n\n",
        text,
    )

    text = re.sub(
        r"[ \t]{2,}",
        " ",
        text,
    )

    return text.strip()


# ============================================================
# FIND FUNCTION CALLS
# ============================================================

def get_function_calls(
    model_content,
):

    function_calls = []

    if not model_content:

        return function_calls

    try:

        parts = (
            model_content.parts
            or []
        )

    except Exception:

        return function_calls

    for part in parts:

        function_call = getattr(
            part,
            "function_call",
            None,
        )

        if function_call:

            function_calls.append(
                function_call
            )

    return function_calls


# ============================================================
# GEMINI ERROR LOG
# ============================================================

def log_gemini_error(
    error,
):

    error_code = getattr(
        error,
        "code",
        None,
    )

    print()
    print(
        "================================"
    )
    print(
        "GEMINI API ERROR"
    )
    print(
        "TYPE:",
        type(error).__name__,
    )
    print(
        "CODE:",
        error_code,
    )
    print(
        "DETAIL:",
        str(error),
    )
    print(
        "================================"
    )

    return error_code


# ============================================================
# TRANSIENT ERROR CHECK
# ============================================================

def is_transient_gemini_error(
    error,
) -> bool:

    error_code = getattr(
        error,
        "code",
        None,
    )

    return error_code in {
        429,
        500,
        502,
        503,
        504,
    }


# ============================================================
# GEMINI REQUEST WITH RETRY
# ============================================================

def generate_with_retry(
    contents,
):

    last_error = None

    for attempt in range(
        MAX_GEMINI_RETRIES + 1
    ):

        try:

            print(
                f"GEMINI REQUEST ATTEMPT "
                f"{attempt + 1}/"
                f"{MAX_GEMINI_RETRIES + 1}"
            )

            return client.models.generate_content(
                model=MODEL_NAME,
                contents=contents,
                config=config,
            )

        except (
            errors.ClientError,
            errors.ServerError,
        ) as error:

            last_error = error

            error_code = (
                log_gemini_error(
                    error
                )
            )

            if not is_transient_gemini_error(
                error
            ):

                raise

            if (
                attempt
                >= MAX_GEMINI_RETRIES
            ):

                raise

            delay = GEMINI_RETRY_DELAYS[
                min(
                    attempt,
                    len(
                        GEMINI_RETRY_DELAYS
                    ) - 1,
                )
            ]

            print(
                f"Transient Gemini error "
                f"{error_code}. "
                f"Retrying in {delay}s..."
            )

            time.sleep(
                delay
            )

        except Exception as error:

            last_error = error

            print(
                "Unexpected Gemini error:",
                repr(error),
            )

            raise

    if last_error:

        raise last_error

    return None


# ============================================================
# GEMINI ERROR MESSAGE
# ============================================================

def gemini_error_message(
    error,
):

    error_code = getattr(
        error,
        "code",
        None,
    )

    error_text = str(
        error
    ).lower()

    if error_code == 429:

        return (
            "Nova is temporarily busy. "
            "Please try again in a moment."
        )

    if error_code in {
        500,
        502,
        503,
        504,
    }:

        return (
            "Nova's AI service is "
            "temporarily unavailable. "
            "Please try again shortly."
        )

    if error_code == 400:

        return (
            "Nova received an invalid "
            "request. Please try again."
        )

    if error_code == 401:

        return (
            "Nova's AI authentication "
            "failed. Please check the "
            "API configuration."
        )

    if error_code == 403:

        return (
            "Nova does not have permission "
            "to use the configured Gemini API."
        )

    if error_code == 404:

        return (
            "The configured Gemini model "
            "is unavailable. Please check "
            "the model configuration."
        )

    if (
        "token" in error_text
        or "context" in error_text
    ):

        return (
            "Nova's request was too large. "
            "Please shorten the conversation "
            "or message and try again."
        )

    return (
        "Nova encountered an AI service "
        "error. Please try again."
    )


# ============================================================
# UPDATE TOOL EVENT
# ============================================================

def update_tool_event(
    tool_events: list,
    tool_name: str,
    arguments: dict,
    result: Any,
    status: str,
):

    # --------------------------------------------------------
    # Find the latest matching running event.
    # Match arguments as well so parallel/same-name tools
    # do not accidentally update the wrong event.
    # --------------------------------------------------------

    for event in reversed(
        tool_events
    ):

        if (
            event.get("type")
            == "tool"
            and event.get("tool")
            == tool_name
            and event.get("status")
            == "running"
            and event.get("arguments")
            == arguments
        ):

            event["status"] = status
            event["result"] = result

            return event

    event = {
        "type": "tool",
        "tool": tool_name,
        "arguments": arguments,
        "input": arguments,
        "result": result,
        "status": status,
    }

    tool_events.append(
        event
    )

    return event


# ============================================================
# FUNCTION RESPONSE BUILDER
# ============================================================
#
# IMPORTANT GEMINI 3 FIX
#
# Gemini 3 returns a unique function-call ID.
#
# The exact same ID must be returned with the function
# response.
#
# Some google-genai SDK versions expose `id` directly through
# Part.from_function_response().
#
# Your installed SDK currently does NOT:
#
# TypeError:
# Part.from_function_response() got an unexpected
# keyword argument 'id'
#
# Therefore this implementation:
#
# 1. Checks whether the helper accepts id.
# 2. Uses it when available.
# 3. Otherwise directly creates types.FunctionResponse,
#    which supports the Gemini function-response structure.
#
# This makes the code compatible with both SDK variants.
# ============================================================

def build_function_response_part(
    function_call,
    result: Any,
):

    tool_name = getattr(
        function_call,
        "name",
        None,
    )

    if not tool_name:

        tool_name = "unknown_tool"

    function_call_id = getattr(
        function_call,
        "id",
        None,
    )

    # --------------------------------------------------------
    # Normalize result
    # --------------------------------------------------------

    if isinstance(
        result,
        dict,
    ):

        response_data = result

    else:

        response_data = {
            "result": result
        }

    # --------------------------------------------------------
    # Debug information
    # --------------------------------------------------------

    print(
        "BUILDING FUNCTION RESPONSE"
    )

    print(
        "FUNCTION NAME:",
        tool_name,
    )

    print(
        "FUNCTION CALL ID:",
        function_call_id,
    )

    # --------------------------------------------------------
    # Gemini 3 should always provide an ID.
    #
    # If it somehow does not, we still create a function
    # response without one instead of crashing.
    # --------------------------------------------------------

    if function_call_id:

        # ====================================================
        # METHOD 1
        # Check whether current SDK helper accepts `id`.
        # ====================================================

        try:

            signature = inspect.signature(
                types.Part.from_function_response
            )

            accepts_id = (
                "id"
                in signature.parameters
            )

        except Exception:

            accepts_id = False


        if accepts_id:

            try:

                print(
                    "FUNCTION RESPONSE MODE:",
                    "Part.from_function_response(id=...)",
                )

                return types.Part.from_function_response(
                    name=tool_name,
                    response=response_data,
                    id=function_call_id,
                )

            except TypeError as error:

                print(
                    "SDK HELPER ID MODE FAILED:",
                    repr(error),
                )


        # ====================================================
        # METHOD 2
        #
        # Directly construct FunctionResponse.
        #
        # This avoids the SDK helper signature mismatch.
        # ====================================================

        try:

            print(
                "FUNCTION RESPONSE MODE:",
                "Direct FunctionResponse",
            )

            function_response = (
                types.FunctionResponse(
                    name=tool_name,
                    response=response_data,
                    id=function_call_id,
                )
            )

            return types.Part(
                function_response=function_response
            )

        except TypeError as error:

            print(
                "DIRECT FunctionResponse WITH ID FAILED:",
                repr(error),
            )


        # ====================================================
        # METHOD 3
        #
        # Some SDK versions may expose FunctionResponse
        # differently. Try the dictionary-based Part
        # structure as a final compatibility fallback.
        # ====================================================

        try:

            print(
                "FUNCTION RESPONSE MODE:",
                "Dictionary fallback",
            )

            return types.Part(
                function_response={
                    "name": tool_name,
                    "response": response_data,
                    "id": function_call_id,
                }
            )

        except Exception as error:

            print(
                "DICTIONARY FUNCTION RESPONSE FAILED:",
                repr(error),
            )

            raise


    # ========================================================
    # NO FUNCTION CALL ID
    #
    # Gemini 3 normally supplies one.
    # Keep this fallback for older models/SDK behavior.
    # ========================================================

    print(
        "WARNING: Gemini function call "
        "did not contain an ID."
    )

    try:

        return types.Part.from_function_response(
            name=tool_name,
            response=response_data,
        )

    except Exception:

        function_response = (
            types.FunctionResponse(
                name=tool_name,
                response=response_data,
            )
        )

        return types.Part(
            function_response=function_response
        )


# ============================================================
# FALLBACK RESPONSE
# ============================================================

def build_tool_fallback_response(
    tool_events: list,
) -> str:

    if not tool_events:

        return (
            "The request could not be completed."
        )

    # --------------------------------------------------------
    # Prefer the most recent completed tool instead of blindly
    # using the last event.
    # --------------------------------------------------------

    completed_events = [
        event
        for event in tool_events
        if event.get("status") == "completed"
    ]

    if completed_events:

        last_event = completed_events[-1]

    else:

        last_event = tool_events[-1]

    tool_name = (
        last_event.get(
            "tool",
            "",
        )
        .lower()
    )

    result = last_event.get(
        "result"
    )

    if not isinstance(
        result,
        dict,
    ):

        return (
            "The requested information "
            "was retrieved successfully."
        )

    if not result.get(
        "success",
        True,
    ):

        return (
            "The requested tool could "
            "not complete successfully."
        )


    # ========================================================
    # WEATHER FALLBACK
    # ========================================================

    if "weather" in tool_name:

        location = result.get(
            "location"
        )

        temperature = result.get(
            "temperature_c"
        )

        feels_like = result.get(
            "feels_like_c"
        )

        humidity = result.get(
            "humidity"
        )

        wind = result.get(
            "wind_speed_kmh"
        )

        if location:

            parts = []

            if temperature is not None:

                parts.append(
                    f"{temperature}°C"
                )

            if feels_like is not None:

                parts.append(
                    f"feels like {feels_like}°C"
                )

            if humidity is not None:

                parts.append(
                    f"humidity {humidity}%"
                )

            if wind is not None:

                parts.append(
                    f"wind {wind} km/h"
                )

            if parts:

                return (
                    f"Weather in {location}: "
                    + ", ".join(parts)
                    + "."
                )

            return (
                f"Weather information for "
                f"{location} was retrieved successfully."
            )


    # ========================================================
    # CALCULATOR FALLBACK
    # ========================================================

    if (
        "calculate" in tool_name
        or "calculator" in tool_name
    ):

        if "result" in result:

            return (
                f"The calculation result is "
                f"{result['result']}."
            )


    # ========================================================
    # GENERIC FALLBACK
    # ========================================================

    return (
        "The requested information was "
        "retrieved successfully, but Nova "
        "could not generate the final response."
    )


# ============================================================
# GENERATE CHAT RESPONSE
# ============================================================

def generate_chat_response(
    message: str,
    conversation: list,
    memories: str = "No stored memories.",
    tool_events: list | None = None,
):

    if tool_events is None:

        tool_events = []


    # ========================================================
    # MESSAGE VALIDATION
    # ========================================================

    message = (
        message.strip()
        if message
        else ""
    )

    if not message:

        return "Please enter a message."

    if len(message) > MAX_MESSAGE_CHARS:

        return (
            "Your message is too long. "
            f"Please keep it under "
            f"{MAX_MESSAGE_CHARS} characters."
        )


    # ========================================================
    # MEMORY
    # ========================================================

    if not memories:

        memories = (
            "No relevant stored memories."
        )

    memories = trim_text(
        memories,
        MAX_SYSTEM_PROMPT_CHARS,
    )


    # ========================================================
    # SYSTEM PROMPT
    # ========================================================

    system_prompt = (
        build_system_prompt(
            memories=memories
        )
    )

    system_prompt = trim_text(
        system_prompt,
        MAX_SYSTEM_PROMPT_CHARS,
    )


    # ========================================================
    # HISTORY
    # ========================================================

    contents = build_history(
        conversation
    )


    # ========================================================
    # CURRENT MESSAGE
    # ========================================================

    contents.append(
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(
                    text=(
                        system_prompt
                        + "\n\n"
                        + "CURRENT USER MESSAGE:\n"
                        + message
                    )
                )
            ],
        )
    )


    # ========================================================
    # AGENT STATE
    # ========================================================

    total_tool_calls = 0

    executed_tool_signatures = set()


    # ========================================================
    # AGENT LOOP
    # ========================================================

    for iteration in range(
        MAX_ITERATIONS
    ):

        print()
        print(
            "================================================"
        )
        print(
            f"AGENT ITERATION {iteration + 1}"
        )
        print(
            "================================================"
        )


        # ====================================================
        # GEMINI REQUEST
        # ====================================================

        try:

            response = generate_with_retry(
                contents=contents
            )

        except (
            errors.ClientError,
            errors.ServerError,
        ) as error:

            if tool_events:

                successful_tools = [
                    event
                    for event in tool_events
                    if event.get(
                        "status"
                    ) == "completed"
                ]

                if successful_tools:

                    return clean_final_response(
                        build_tool_fallback_response(
                            tool_events
                        )
                    )

            return gemini_error_message(
                error
            )

        except Exception as error:

            print(
                "Unexpected Gemini error:",
                repr(error),
            )

            if tool_events:

                return clean_final_response(
                    build_tool_fallback_response(
                        tool_events
                    )
                )

            return (
                "Nova encountered an "
                "unexpected AI service error."
            )


        # ====================================================
        # RESPONSE VALIDATION
        # ====================================================

        if not response:

            return (
                "Nova did not receive "
                "a response."
            )

        if not response.candidates:

            return (
                "Nova did not receive "
                "a valid response."
            )

        candidate = (
            response.candidates[0]
        )

        model_content = (
            candidate.content
        )


        if not model_content:

            answer = get_response_text(
                response
            )

            if answer:

                return clean_final_response(
                    answer
                )

            return (
                "Nova returned an "
                "empty response."
            )


        # ====================================================
        # APPEND MODEL RESPONSE
        # ====================================================
        #
        # VERY IMPORTANT:
        #
        # We preserve the complete model Content object,
        # including function-call metadata and Gemini 3
        # thought signatures.
        #
        # Do NOT reconstruct the model response manually.
        # ====================================================

        contents.append(
            model_content
        )


        # ====================================================
        # FIND TOOL CALLS
        # ====================================================

        function_calls = (
            get_function_calls(
                model_content
            )
        )


        # ====================================================
        # NORMAL TEXT RESPONSE
        # ====================================================

        if not function_calls:

            answer = get_response_text(
                response
            )

            if answer:

                return clean_final_response(
                    answer
                )

            return (
                "I couldn't generate "
                "a response."
            )


        # ====================================================
        # TOOL CALL LIMIT
        # ====================================================

        if (
            total_tool_calls
            + len(function_calls)
            > MAX_TOOL_CALLS
        ):

            return (
                "Nova stopped tool execution "
                "because too many tool calls "
                "were requested."
            )


        function_response_parts = []


        # ====================================================
        # PROCESS TOOL CALLS
        # ====================================================

        for function_call in function_calls:

            tool_name = getattr(
                function_call,
                "name",
                None,
            )

            if not tool_name:

                continue

            raw_args = getattr(
                function_call,
                "args",
                None,
            )

            tool_args = {}

            if raw_args:

                try:

                    tool_args = dict(
                        raw_args
                    )

                except Exception:

                    tool_args = {}


            function_call_id = getattr(
                function_call,
                "id",
                None,
            )

            print(
                "FUNCTION CALL:",
                tool_name,
            )

            print(
                "FUNCTION CALL ID:",
                function_call_id,
            )

            print(
                "ARGUMENTS:",
                tool_args,
            )


            # =================================================
            # DUPLICATE TOOL PROTECTION
            # =================================================

            signature = (
                tool_name
                + ":"
                + safe_json_dumps(
                    tool_args
                )
            )

            if (
                signature
                in executed_tool_signatures
            ):

                duplicate_result = {
                    "success": False,
                    "error": (
                        "This exact tool call "
                        "was already executed. "
                        "Use the previous result."
                    ),
                }

                function_response_parts.append(
                    build_function_response_part(
                        function_call=function_call,
                        result=duplicate_result,
                    )
                )

                continue


            executed_tool_signatures.add(
                signature
            )

            total_tool_calls += 1


            # =================================================
            # TOOL EVENT
            # =================================================

            tool_events.append(
                {
                    "type": "tool",
                    "tool": tool_name,
                    "arguments": tool_args,
                    "input": tool_args,
                    "status": "running",
                }
            )


            # =================================================
            # EXECUTE TOOL
            # =================================================

            result = execute_tool(
                name=tool_name,
                arguments=tool_args,
            )


            # =================================================
            # DETERMINE STATUS
            # =================================================

            if isinstance(
                result,
                dict,
            ):

                success = result.get(
                    "success",
                    True,
                )

            else:

                success = True


            tool_status = (
                "completed"
                if success
                else "error"
            )


            update_tool_event(
                tool_events=tool_events,
                tool_name=tool_name,
                arguments=tool_args,
                result=result,
                status=tool_status,
            )


            # =================================================
            # BUILD FUNCTION RESPONSE
            # =================================================

            try:

                function_response_part = (
                    build_function_response_part(
                        function_call=function_call,
                        result=result,
                    )
                )

                function_response_parts.append(
                    function_response_part
                )

            except Exception as error:

                print(
                    "FUNCTION RESPONSE BUILD ERROR:",
                    repr(error),
                )

                return (
                    "Nova executed the "
                    f"{tool_name} tool successfully, "
                    "but could not send its result "
                    "back to Gemini."
                )


        # ====================================================
        # INVALID TOOL RESPONSE
        # ====================================================

        if not function_response_parts:

            return (
                "Nova received an invalid "
                "tool request and could not "
                "continue."
            )


        # ====================================================
        # SEND TOOL RESULTS BACK TO GEMINI
        # ====================================================
        #
        # Gemini 3 function calling sequence:
        #
        # 1. user message
        # 2. model function call
        # 3. user function response
        # 4. model final answer
        #
        # The function response MUST contain the same
        # function-call ID returned by Gemini.
        # ====================================================

        contents.append(
            types.Content(
                role="user",
                parts=function_response_parts,
            )
        )


    # ========================================================
    # MAX ITERATIONS
    # ========================================================

    if tool_events:

        return clean_final_response(
            build_tool_fallback_response(
                tool_events
            )
        )

    return (
        "Nova reached the maximum number "
        "of processing steps. Please try "
        "again with a more specific request."
    )