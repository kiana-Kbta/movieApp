import re
from bs4 import BeautifulSoup
import ollama
import requests
from pipeline.wiki_search import API_URL, HEADERS, search_titles, get_page_content

MODEL = "llama3.2"

SAME_SHOW_PROMPT = """You get the introductions of two Wikipedia pages. Page A is about a TV show.
Decide if page B is about the same TV show (for example its episode list or one of its seasons).
A different show with a similar name is not the same show.
Reply with only yes or no."""


def get_page_links(title):
    params = {
        "action": "parse",
        "page": title,
        "prop": "links",
        "redirects": 1,
        "format": "json",
    }
    response = requests.get(API_URL, params=params, headers=HEADERS, timeout=15)
    response.raise_for_status()
    data = response.json()
    if "parse" not in data:
        return []
    #ns 0 = normal articles, "exists" = the page is really there
    return [link["*"] for link in data["parse"]["links"] if link["ns"] == 0 and "exists" in link]


def find_candidate_links(show_name, pages, limit=12):
    main_page = search_titles(f"{show_name} tv series", limit=1)
    candidates = []
    for page in main_page + pages:
        for title in get_page_links(page):
            if show_name.lower() in title.lower() and title not in main_page + pages + candidates:
                candidates.append(title)
    #False sorts before True, so titles with these words come first
    candidates.sort(key=lambda t: not re.search(r"season|series|episode", t, re.IGNORECASE))
    return candidates[:limit]


def read_page(title):
    params = {"action": "parse", "page": title, "prop": "text", "redirects": 1, "format": "json"}
    response = requests.get(API_URL, params=params, headers=HEADERS, timeout=15)
    response.raise_for_status()
    data = response.json()
    if "parse" not in data:
        return None
    soup = BeautifulSoup(data["parse"]["text"]["*"], "html.parser")
    paragraphs = [p.get_text().strip() for p in soup.find_all("p")]
    return {
        "title": data["parse"]["title"],   #the real title, after redirects
        "summaries": len(soup.find_all("div", class_="shortSummaryText")),
        "intro": next((p for p in paragraphs if len(p) > 60), "")[:500],
    }


def is_same_show(main_page, page):
    text = (f"Page A: {main_page['title']}\n{main_page['intro']}\n\n"
            f"Page B: {page['title']}\n{page['intro']}")
    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": SAME_SHOW_PROMPT},
            {"role": "user", "content": text},
        ],
        options={"temperature": 0, "num_predict": 4},
    )
    return response["message"]["content"].strip().lower().startswith("yes")


def find_missing_episodes(show_name, pages, episodes):
    main_titles = search_titles(f"{show_name} tv series", limit=1)
    if not main_titles:
        return []
    main_page = read_page(main_titles[0])

    seasons = {episode["season"] for episode in episodes}   #seasons we already have
    checked = set(pages)
    missing = []

    #1. code: go through the possible pages
    for title in find_candidate_links(show_name, pages):
        page = read_page(title)
        if page is None or page["title"] in checked:
            continue
        checked.add(page["title"])

        #2. code: does it have summaries?  3. AI: is it the same show?
        if page["summaries"] == 0 or not is_same_show(main_page, page):
            continue

        #4. code: keep only the seasons we don't have
        new = [e for e in get_page_content([page["title"]], show_name) if e["season"] not in seasons]
        missing += new
        seasons |= {e["season"] for e in new}   #|= adds them to the set

    return missing
