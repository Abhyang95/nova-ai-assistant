from ddgs import DDGS


# ============================================================
# WEB SEARCH
# ============================================================

def web_search(
    query: str,
    max_results: int = 5,
) -> dict:
    """
    Search the web for current information.
    """

    try:

        query = (
            query.strip()
            if query
            else ""
        )

        if not query:

            return {
                "success": False,
                "query": "",
                "error": "Search query cannot be empty.",
                "results": [],
            }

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

        results = []

        with DDGS() as ddgs:

            search_results = ddgs.text(
                query,
                max_results=max_results,
            )

            for item in search_results:

                results.append(
                    {
                        "title": item.get(
                            "title",
                            "",
                        ),
                        "url": item.get(
                            "href",
                            "",
                        ),
                        "snippet": item.get(
                            "body",
                            "",
                        ),
                    }
                )

        return {
            "success": True,
            "query": query,
            "results": results,
        }

    except Exception as error:

        return {
            "success": False,
            "query": query,
            "error": str(error),
            "results": [],
        }