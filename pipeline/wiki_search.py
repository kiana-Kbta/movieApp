import re
from bs4 import BeautifulSoup
import requests
import time
from config import WIKI_CONTACT

API_URL = "https://en.wikipedia.org/w/api.php"
HEADERS = {"User-Agent": f"movieApp-project/0.1 ({WIKI_CONTACT})" if WIKI_CONTACT else "movieApp-project/0.1"}


def wiki_get(params):
    for attempt in range(3):
        response = requests.get(API_URL, params=params, headers=HEADERS, timeout=15)
        if response.status_code != 429:
            break
        #too many requests: wait as long as Wikipedia asks, or 10 seconds
        wait = response.headers.get("Retry-After", "")
        time.sleep(int(wait) if wait.isdigit() else 10)
    response.raise_for_status()
    time.sleep(0.5)   #small pause so we don't send requests too fast
    return response.json()


def search_titles(query, limit=50):
    params = {
        "action": "query",
        "list": "search",
        "srsearch": query,
        "srlimit": limit,
        "format": "json",
    }

    #sometimes the reply has no "query" in it, so try up to 3 times
    for attempt in range(3):
        data = wiki_get(params)
        if "query" in data:
            return [item["title"] for item in data["query"]["search"]]
        time.sleep(2)

    raise RuntimeError(f"Wikipedia search failed: {data}")


def has_episodes_section(title):
    params = {
        "action": "parse",
        "page": title,
        "prop": "sections",
        "redirects": 1,
        "format": "json",
    }

    data = wiki_get(params)
    #pages that don't exist come back with "error" instead of "parse"
    if "parse" not in data:
        return False
    section_names = [s["line"].lower() for s in data["parse"]["sections"]]
    return "episodes" in section_names


def search_season_pages(show_name):
    name = re.escape(show_name)

    #1. separate season pages, e.g. "The Umbrella Academy season 2"
    titles = search_titles(f"{show_name} season")
    season_pages = [t for t in titles if re.fullmatch(rf"(the )?{name} season \d+", t, re.IGNORECASE)]

    #2. the "List of <show> episodes" page, which can hold seasons without their own page
    titles = search_titles(f"list of {show_name} episodes", limit=10)
    list_pages = [t for t in titles if re.fullmatch(rf"list of (the )?{name} episodes", t, re.IGNORECASE)]

    if season_pages or list_pages:
        return season_pages + list_pages[:1]

    #3. no season pages, use the main article if it lists the episodes
    #only check the top few results
    for title in search_titles(show_name, limit=5):
        if has_episodes_section(title):
            return [title]

    #4. nothing found
    return []

def season_from_heading(text):
    #"Season 1 (2014)" or "Series 1 (2016)" -> 1
    match = re.search(r"(?:season|series)\s+(\d+)", text, re.IGNORECASE)
    if match:
        return int(match.group(1))
    #no number, e.g. "Special (2016)": keep the text
    return text

def get_page_content(titles, show_name):
    episodes_array = []
    for title in titles:
        season_match = re.search(r"season (\d+)", title, re.IGNORECASE)
        season_number=0

        if season_match:
            season_number = int(season_match.group(1))
        params = {
            "action": "parse",
            "page": title,
            "prop": "text",
            "redirects": 1,
            "format":"json"
        }

        data = wiki_get(params)

        # 2. Parse the HTML content using Beautiful Soup



        soup = BeautifulSoup(data["parse"]["text"]["*"], "html.parser")
        episodes_summaries = soup.find_all('div', attrs={"class": "shortSummaryText"})
        old_season_number=1
        episode_num=1
        for i, summary in enumerate(episodes_summaries, start=1):

            if season_number!=0:
                episode_dict={"show":show_name,"season":season_number, "episode":episode_num,"summary":summary.get_text().strip()}
            else:
                heading = summary.find_previous(["h2", "h3"])
                if heading.get_text(strip=True)=="Episodes":
                    new_season_number=1
                else:
                    new_season_number=season_from_heading(heading.get_text().strip())
                    if new_season_number!=old_season_number:
                        old_season_number=new_season_number
                        episode_num=1
                episode_dict = {"show":show_name,"season": new_season_number , "episode": episode_num, "summary": summary.get_text().strip()}
            episodes_array.append(episode_dict)
            episode_num+=1

        time.sleep(1)
    return episodes_array


def get_show_content(show_name):
    titles=search_season_pages(show_name)
    episodes_array=get_page_content(titles,show_name)
    return episodes_array

if __name__ == "__main__":
    for show in ["chernobyl"]:
        print(show, "->", get_show_content(show))
