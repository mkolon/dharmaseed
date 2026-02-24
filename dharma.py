# Install requests and bs4, and then run this. 
# I snagged 10 pages but didn't take any more since this will 
# total about 1.5 TB!

from time import sleep

import requests
from bs4 import BeautifulSoup

LINK_SELECTOR = ".talkbutton a"
BASE_URL = "https://dharmaseed.org"
FIRST_PAGE = 1
LAST_PAGE = 4563
FILE_DIR = "data"


def get_url(page_number: int) -> str:
    return f"https://dharmaseed.org/talks/?page={page_number}"


def fetch_page_content(url: str) -> str:
    response = requests.get(url)
    response.raise_for_status()
    return response.text


def get_talks(html_content: str) -> list[str]:
    soup = BeautifulSoup(html_content, "html.parser")
    talk_elements = soup.select(LINK_SELECTOR)
    for element in talk_elements:
        # relative link
        link = element.get("href")
        if not link:
            continue
        if "mp3" not in link:
            continue
        yield link


def download_talk(talk_url: str):
    response = requests.get(talk_url)
    response.raise_for_status()
    filename = FILE_DIR + "/" + talk_url.split("/")[-1]
    with open(filename, "wb") as file:
        file.write(response.content)


if __name__ == "__main__":
    for page_number in range(FIRST_PAGE, LAST_PAGE + 1):
        print(f"Processing page {page_number}...")
        url = get_url(page_number)
        html_content = fetch_page_content(url)
        talks = get_talks(html_content)
        for talk in talks:
            full_talk_url = BASE_URL + talk
            print(f"Downloading: {full_talk_url}")
            download_talk(full_talk_url)
            sleep(1)

            