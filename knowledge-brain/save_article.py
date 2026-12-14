
import requests
import json
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from pathlib import Path

ARTICLE_URL = "https://support.brilliantdirectories.com/support/solutions/articles/12000065940-guide-1-how-to-connect-a-live-domain-name"


def extract_article(url):
    response = requests.get(url, timeout=30)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    article = soup.find("article", id="article-body")

    if article is None:
        print("Article content not found:", url)
        return None

    # Extract title
    section = soup.find("section", id=lambda value: value and value.startswith("article-show-"))
    heading = section.find(["h1", "h2"]) if section else None

    title = heading.get_text(strip=True) if heading else "Title not found"

    # Extract article text
    content = article.get_text(separator="\n", strip=True)

    # Extract article images
    images = []

    for img in article.find_all("img"):
        image_url = img.get("src") or img.get("data-src")
        image_alt = img.get("alt", "")

        if image_url:
            images.append({
                "url": urljoin(url, image_url),
                "description": image_alt
            })

    return {
        "title": title,
        "url": url,
        "content": content,
        "images": images
    }


# Extract the article
article_data = extract_article(ARTICLE_URL)

if article_data:
    # Create the storage folder
    output_folder = Path("data/articles")
    output_folder.mkdir(parents=True, exist_ok=True)

    # Create a JSON filename
    filename = "12000065940.json"
    file_path = output_folder / filename

    # Save article data
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(article_data, file, indent=4, ensure_ascii=False)

    print("Article saved successfully!")
    print("File location:", file_path)
    print("Article title:", article_data["title"])
    print("Images found:", len(article_data["images"]))
