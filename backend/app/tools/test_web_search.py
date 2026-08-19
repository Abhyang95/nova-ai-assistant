from app.tools.web_search import web_search


if __name__ == "__main__":

    result = web_search(
        "latest artificial intelligence news",
        5,
    )

    print(result)