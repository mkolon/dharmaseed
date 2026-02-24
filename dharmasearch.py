from time import sleep
from urllib.parse import quote_plus
import os

import requests
from bs4 import BeautifulSoup

LINK_SELECTOR = ".talkbutton a"
BASE_URL = "https://dharmaseed.org"
FIRST_PAGE = 1
FILE_DIR = "/Users/mkolon/Documents/dharmatalkrecordings/data"

# Server-side filtering:
# Use plain words (matches title OR description) and/or modifiers like title:
# Examples:
#   "metta"                     -> metta in title or description
#   "title:metta"               -> metta in title only
#   "title:metta title:compassion" -> BOTH fragments in title
# See Dharma Seed search instructions for more modifiers. :contentReference[oaicite:1]{index=1}
# metta by: ajahn sucitto type: q&a
# IMS talks by Sharon Salzberg, 2010–2015, under 45 minutes
# by: sharon salzberg at: ims after: 2010 before: 2016 under: 45
# Meditations (not talks) with “body” in the title
# title: body type: meditation
# SEARCH_QUERY = "dependent origination by: joseph goldstein at: ims type: talk after: 2015"

SEARCH_QUERY = "emptiness by: joseph goldstein type: talk"
# SEARCH_QUERY = "by: armstrong"


PAGE_ITEMS = 100
SORT = "-rec_date"  # newest first (optional)

def get_url(page_number: int) -> str:
    q = quote_plus(SEARCH_QUERY)
    return (
        f"{BASE_URL}/talks/"
        f"?page={page_number}"
        f"&page_items={PAGE_ITEMS}"
        f"&sort={SORT}"
        f"&search={q}"
    )

def fetch_page_content(session: requests.Session, url: str) -> str:
    response = session.get(url, timeout=30)
    response.raise_for_status()
    return response.text

def get_talks(html_content: str):
    soup = BeautifulSoup(html_content, "html.parser")
    for element in soup.select(LINK_SELECTOR):
        link = element.get("href")
        if not link:
            continue
        if "mp3" not in link:
            continue
        yield link  # relative link like /talks/audio/...mp3

def download_talk(session: requests.Session, talk_url: str):
    os.makedirs(FILE_DIR, exist_ok=True)
    filename = os.path.join(FILE_DIR, talk_url.split("/")[-1])

    # Avoid re-downloading if already present
    if os.path.exists(filename):
        print(f"Already have: {filename}")
        return

    # Stream to reduce memory; still one GET per file
    with session.get(talk_url, stream=True, timeout=60) as r:
        r.raise_for_status()
        with open(filename, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 256):
                if chunk:
                    f.write(chunk)

if __name__ == "__main__":
    with requests.Session() as session:
        page_number = FIRST_PAGE
        while True:
            url = get_url(page_number)
            print(f"Processing page {page_number}: {url}")
            html_content = fetch_page_content(session, url)

            talks = list(get_talks(html_content))
            if not talks:
                print("No more matching talks; stopping.")
                break

            for talk in talks:
                full_talk_url = BASE_URL + talk
                print(f"Downloading: {full_talk_url}")
                download_talk(session, full_talk_url)
                sleep(1)  # keep being polite

            page_number += 1

