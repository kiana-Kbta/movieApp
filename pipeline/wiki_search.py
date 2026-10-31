import re
from bs4 import BeautifulSoup
import requests
import time

API_URL = "https://en.wikipedia.org/w/api.php"
HEADERS = {"User-Agent": "movieApp-project/0.1 (https://github.com/kiana-Kbta/movieApp)"}


def search_titles(query, limit=50):
    params = {
        "action": "query",
        "list": "search",
        "srsearch": query,
        "srlimit": limit,
        "format": "json",
    }

    response = requests.get(API_URL, params=params, headers=HEADERS)
    response.raise_for_status()
    data = response.json()
    #get titles of the pages returned
    search_results = data["query"]["search"]
    return [item["title"] for item in search_results]


def has_episodes_section(title):
    params = {
        "action": "parse",
        "page": title,
        "prop": "sections",
        "redirects": 1,
        "format": "json",
    }

    response = requests.get(API_URL, params=params, headers=HEADERS)
    response.raise_for_status()
    data = response.json()
    #pages that don't exist come back with "error" instead of "parse"
    if "parse" not in data:
        return False
    section_names = [s["line"].lower() for s in data["parse"]["sections"]]
    return "episodes" in section_names


def search_season_pages(show_name):
    #1. separate season pages, e.g. "The Umbrella Academy season 2"
    titles = search_titles(f"{show_name} season")
    #keep only titles that are exactly "<show name> season <number>", with an optional "The" in front
    #re.escape makes characters like "." or "?" in a show name count as plain text
    pattern = rf"(the )?{re.escape(show_name)} season \d+"
    matches = [t for t in titles if re.fullmatch(pattern, t, re.IGNORECASE)]
    if matches:
        return matches

    #2. no season pages, use the main article if it lists the episodes
    #only check the top few results
    for title in search_titles(show_name, limit=5):
        if has_episodes_section(title):
            return [title]

    #3. nothing found
    return []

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

        response = requests.get(API_URL, params=params, headers=HEADERS)
        response.raise_for_status()
        data=response.json()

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
                    new_season_number=heading.get_text(strip=True)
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
