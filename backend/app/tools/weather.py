import requests


# ============================================================
# API URLS
# ============================================================

GEOCODING_URL = (
    "https://geocoding-api.open-meteo.com/v1/search"
)

WEATHER_URL = (
    "https://api.open-meteo.com/v1/forecast"
)


# ============================================================
# WEATHER
# ============================================================

def get_weather(
    location: str,
) -> dict:
    """
    Get current weather for a location.
    """

    try:

        location = (
            location.strip()
            if location
            else ""
        )

        if not location:

            return {
                "success": False,
                "error": (
                    "Location cannot be empty."
                ),
            }

        # ====================================================
        # GEOCODING
        # ====================================================

        geo_response = requests.get(
            GEOCODING_URL,
            params={
                "name": location,
                "count": 1,
                "language": "en",
                "format": "json",
            },
            timeout=10,
        )

        geo_response.raise_for_status()

        geo_data = (
            geo_response.json()
        )

        results = geo_data.get(
            "results",
            [],
        )

        if not results:

            return {
                "success": False,
                "error": (
                    f"Could not find location: "
                    f"{location}"
                ),
            }

        place = results[0]

        latitude = place.get(
            "latitude"
        )

        longitude = place.get(
            "longitude"
        )

        if (
            latitude is None
            or longitude is None
        ):

            return {
                "success": False,
                "error": (
                    "Location coordinates were not found."
                ),
            }

        city = place.get(
            "name",
            location,
        )

        country = place.get(
            "country",
            "",
        )

        # ====================================================
        # WEATHER
        # ====================================================

        weather_response = requests.get(
            WEATHER_URL,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": (
                    "temperature_2m,"
                    "relative_humidity_2m,"
                    "apparent_temperature,"
                    "precipitation,"
                    "rain,"
                    "weather_code,"
                    "wind_speed_10m"
                ),
                "timezone": "auto",
            },
            timeout=10,
        )

        weather_response.raise_for_status()

        weather_data = (
            weather_response.json()
        )

        current = weather_data.get(
            "current",
            {},
        )

        return {
            "success": True,
            "location": city,
            "country": country,
            "latitude": latitude,
            "longitude": longitude,
            "temperature_c": current.get(
                "temperature_2m"
            ),
            "feels_like_c": current.get(
                "apparent_temperature"
            ),
            "humidity": current.get(
                "relative_humidity_2m"
            ),
            "precipitation_mm": current.get(
                "precipitation"
            ),
            "rain_mm": current.get(
                "rain"
            ),
            "wind_speed_kmh": current.get(
                "wind_speed_10m"
            ),
            "weather_code": current.get(
                "weather_code"
            ),
            "timezone": weather_data.get(
                "timezone"
            ),
        }

    except requests.RequestException as error:

        return {
            "success": False,
            "error": (
                f"Weather API error: {error}"
            ),
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error),
        }