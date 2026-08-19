from app.tools.weather import get_weather


if __name__ == "__main__":

    result = get_weather(
        "Nashik"
    )

    print(result)