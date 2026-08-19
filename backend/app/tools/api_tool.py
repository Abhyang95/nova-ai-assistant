import os
from typing import Any

import requests
from urllib.parse import urlparse


# ============================================================
# NOVA API TOOL SECURITY
# ============================================================

ALLOWED_METHODS = {
    "GET",
    "POST",
}


# ============================================================
# ALLOWED PUBLIC API DOMAINS
# ============================================================

ALLOWED_DOMAINS = {
    "api.open-meteo.com",
    "geocoding-api.open-meteo.com",
}


# ============================================================
# SECURITY LIMITS
# ============================================================

MAX_URL_LENGTH = 2000

MAX_PARAMS = 30

MAX_BODY_FIELDS = 30

MAX_RESPONSE_CHARS = 10000

REQUEST_TIMEOUT = 15


# ============================================================
# DOMAIN VALIDATION
# ============================================================

def _is_allowed_domain(
    url: str,
) -> bool:

    try:

        parsed = urlparse(
            url
        )

        # ----------------------------------------------------
        # Require HTTPS
        # ----------------------------------------------------

        if parsed.scheme.lower() != "https":

            return False

        hostname = (
            parsed.hostname
            or ""
        ).lower()

        if not hostname:

            return False

        # ----------------------------------------------------
        # Exact domain allow-list
        # ----------------------------------------------------

        if hostname not in ALLOWED_DOMAINS:

            return False

        return True

    except Exception:

        return False


# ============================================================
# URL VALIDATION
# ============================================================

def _validate_url(
    url: str,
) -> tuple[bool, str]:

    if not url:

        return (
            False,
            "API URL cannot be empty.",
        )

    if len(url) > MAX_URL_LENGTH:

        return (
            False,
            "API URL is too long.",
        )

    try:

        parsed = urlparse(
            url
        )

    except Exception:

        return (
            False,
            "Invalid API URL.",
        )

    if parsed.scheme.lower() != "https":

        return (
            False,
            "Only HTTPS API requests are allowed.",
        )

    if not parsed.hostname:

        return (
            False,
            "API URL must contain a valid hostname.",
        )

    if not _is_allowed_domain(
        url
    ):

        return (
            False,
            (
                "This API domain is not allowed "
                "by Nova's API security policy."
            ),
        )

    return (
        True,
        "",
    )


# ============================================================
# PARAMETER VALIDATION
# ============================================================

def _validate_params(
    params: Any,
) -> tuple[bool, dict, str]:

    if params is None:

        return (
            True,
            {},
            "",
        )

    if not isinstance(
        params,
        dict,
    ):

        return (
            False,
            {},
            "API params must be a JSON object.",
        )

    if len(params) > MAX_PARAMS:

        return (
            False,
            {},
            (
                f"API request cannot contain more than "
                f"{MAX_PARAMS} query parameters."
            ),
        )

    return (
        True,
        params,
        "",
    )


# ============================================================
# BODY VALIDATION
# ============================================================

def _validate_body(
    body: Any,
) -> tuple[bool, dict, str]:

    if body is None:

        return (
            True,
            {},
            "",
        )

    if not isinstance(
        body,
        dict,
    ):

        return (
            False,
            {},
            "API body must be a JSON object.",
        )

    if len(body) > MAX_BODY_FIELDS:

        return (
            False,
            {},
            (
                f"API request body cannot contain more than "
                f"{MAX_BODY_FIELDS} fields."
            ),
        )

    return (
        True,
        body,
        "",
    )


# ============================================================
# API REQUEST
# ============================================================

def api_request(
    url: str,
    method: str = "GET",
    params: dict | None = None,
    body: dict | None = None,
) -> dict:

    """
    Make a controlled and security-restricted HTTP API request.

    Security rules:

    - HTTPS only
    - GET and POST only
    - Exact domain allow-list
    - Limited URL length
    - Limited query parameters
    - Limited request body size
    - Request timeout
    - Response size protection
    """

    try:

        # ====================================================
        # URL
        # ====================================================

        url = (
            url.strip()
            if url
            else ""
        )

        valid_url, url_error = (
            _validate_url(
                url
            )
        )

        if not valid_url:

            return {
                "success": False,
                "error": url_error,
            }

        # ====================================================
        # METHOD
        # ====================================================

        method = (
            method.upper()
            if method
            else "GET"
        )

        if method not in ALLOWED_METHODS:

            return {
                "success": False,
                "error": (
                    f"HTTP method {method} "
                    "is not allowed."
                ),
            }

        # ====================================================
        # PARAMS
        # ====================================================

        params_valid, validated_params, params_error = (
            _validate_params(
                params
            )
        )

        if not params_valid:

            return {
                "success": False,
                "error": params_error,
            }

        # ====================================================
        # BODY
        # ====================================================

        body_valid, validated_body, body_error = (
            _validate_body(
                body
            )
        )

        if not body_valid:

            return {
                "success": False,
                "error": body_error,
            }

        # ====================================================
        # DEBUG
        # ====================================================

        print()
        print(
            "================================"
        )
        print(
            "SECURE API REQUEST"
        )
        print(
            "METHOD:",
            method,
        )
        print(
            "DOMAIN:",
            urlparse(url).hostname,
        )
        print(
            "================================"
        )

        # ====================================================
        # HTTP REQUEST
        # ====================================================

        response = requests.request(
            method=method,
            url=url,
            params=validated_params,
            json=validated_body,
            timeout=REQUEST_TIMEOUT,
            allow_redirects=False,
            headers={
                "User-Agent":
                    "Nova-AI-Assistant/1.0",
                "Accept":
                    "application/json",
            },
        )

        # ====================================================
        # REDIRECT PROTECTION
        # ====================================================

        if response.is_redirect:

            return {
                "success": False,
                "error": (
                    "API redirects are not allowed "
                    "for security reasons."
                ),
            }

        # ====================================================
        # HTTP STATUS
        # ====================================================

        if not response.ok:

            return {
                "success": False,
                "status_code": response.status_code,
                "error": (
                    f"API request failed with "
                    f"HTTP {response.status_code}."
                ),
            }

        # ====================================================
        # RESPONSE SIZE PROTECTION
        # ====================================================

        response_text = (
            response.text
        )

        if len(response_text) > MAX_RESPONSE_CHARS:

            response_text = (
                response_text[
                    :MAX_RESPONSE_CHARS
                ]
                + "\n[Response truncated]"
            )

        # ====================================================
        # RESPONSE TYPE
        # ====================================================

        content_type = (
            response.headers.get(
                "content-type",
                "",
            ).lower()
        )

        if (
            "application/json"
            in content_type
        ):

            try:

                data = response.json()

            except ValueError:

                return {
                    "success": False,
                    "status_code": response.status_code,
                    "error": (
                        "API returned invalid JSON."
                    ),
                }

        else:

            data = response_text

        # ====================================================
        # SUCCESS
        # ====================================================

        return {
            "success": True,
            "status_code": response.status_code,
            "data": data,
        }

    # ========================================================
    # REQUEST TIMEOUT
    # ========================================================

    except requests.Timeout:

        return {
            "success": False,
            "error": (
                "The API request timed out. "
                "Please try again later."
            ),
        }

    # ========================================================
    # CONNECTION ERROR
    # ========================================================

    except requests.ConnectionError:

        return {
            "success": False,
            "error": (
                "Nova could not connect to the API."
            ),
        }

    # ========================================================
    # REQUEST ERROR
    # ========================================================

    except requests.RequestException as error:

        print(
            "API request error:",
            repr(error),
        )

        return {
            "success": False,
            "error": (
                "The API request failed."
            ),
        }

    # ========================================================
    # UNEXPECTED ERROR
    # ========================================================

    except Exception as error:

        print(
            "Unexpected API tool error:",
            repr(error),
        )

        return {
            "success": False,
            "error": (
                "Nova encountered an unexpected "
                "API tool error."
            ),
        }