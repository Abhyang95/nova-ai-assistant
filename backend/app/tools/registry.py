from app.tools.calculator import calculate
from app.tools.web_search import web_search
from app.tools.weather import get_weather
from app.tools.python_tool import python_analysis
from app.tools.api_tool import api_request


# ============================================================
# TOOL FUNCTIONS
# ============================================================

TOOL_FUNCTIONS = {
    "calculate": calculate,
    "web_search": web_search,
    "get_weather": get_weather,
    "python_analysis": python_analysis,
    "api_request": api_request,
}


# ============================================================
# TOOL DECLARATIONS
# ============================================================

TOOL_DECLARATIONS = [

    # ========================================================
    # CALCULATOR
    # ========================================================

    {
        "name": "calculate",

        "description": (
            "Perform mathematical calculations. "
            "Use this instead of calculating arithmetic manually."
        ),

        "parameters": {
            "type": "object",

            "properties": {

                "expression": {
                    "type": "string",

                    "description": (
                        "Mathematical expression to calculate. "
                        "Examples: 25*40, 100/4, "
                        "(50+25)*2."
                    ),
                },

            },

            "required": [
                "expression"
            ],
        },
    },

    # ========================================================
    # WEB SEARCH
    # ========================================================

    {
        "name": "web_search",

        "description": (
            "Search the internet for current, "
            "recent or up-to-date information."
        ),

        "parameters": {
            "type": "object",

            "properties": {

                "query": {
                    "type": "string",

                    "description": (
                        "The web search query."
                    ),
                },

                "max_results": {
                    "type": "integer",

                    "description": (
                        "Maximum number of search results. "
                        "Use between 1 and 10."
                    ),
                },

            },

            "required": [
                "query"
            ],
        },
    },

    # ========================================================
    # WEATHER
    # ========================================================

    {
        "name": "get_weather",

        "description": (
            "Get current weather information "
            "for a specified location."
        ),

        "parameters": {
            "type": "object",

            "properties": {

                "location": {
                    "type": "string",

                    "description": (
                        "City or location name."
                    ),
                },

            },

            "required": [
                "location"
            ],
        },
    },

    # ========================================================
    # PYTHON ANALYSIS
    # ========================================================

    {
        "name": "python_analysis",

        "description": (
            "Perform safe mathematical and "
            "numerical analysis calculations "
            "when structured computation is useful."
        ),

        "parameters": {
            "type": "object",

            "properties": {

                "expression": {
                    "type": "string",

                    "description": (
                        "Safe mathematical expression. "
                        "Supported functions include "
                        "sqrt, sin, cos, tan, log, "
                        "floor, ceil, min, max and round."
                    ),
                },

            },

            "required": [
                "expression"
            ],
        },
    },

    # ========================================================
    # API REQUEST
    # ========================================================

    {
        "name": "api_request",

        "description": (
            "Call an explicitly requested public HTTP API. "
            "Only HTTPS requests to Nova-approved public API "
            "domains are permitted. GET and POST are supported."
        ),

        "parameters": {
            "type": "object",

            "properties": {

                "url": {
                    "type": "string",

                    "description": (
                        "Complete HTTPS API URL."
                    ),
                },

                "method": {
                    "type": "string",

                    "enum": [
                        "GET",
                        "POST",
                    ],

                    "description": (
                        "HTTP method."
                    ),
                },

                "params": {
                    "type": "object",

                    "description": (
                        "Optional query parameters."
                    ),
                },

                "body": {
                    "type": "object",

                    "description": (
                        "Optional JSON request body."
                    ),
                },

            },

            "required": [
                "url"
            ],
        },
    },
]