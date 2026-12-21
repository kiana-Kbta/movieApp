import requests


def get_poster_url(show_name: str) -> str | None:
    try:
        response = requests.get(
            "https://api.tvmaze.com/singlesearch/shows",
            params={"q": show_name},
            timeout=5,
        )
        response.raise_for_status()
        image = response.json()["image"]
    except requests.RequestException:
        return None

    if image is None:
        return None
    return image["medium"]
