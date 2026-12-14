
import requests
import json
import time
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from pathlib import Path

from scrape_sitemap import get_sitemap_urls

OUTPUT_FOLDER = Path("data/articles")
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": "AI-Tech-Consultant-KnowledgeBrain/1.0"
}


def extract_article(url):
    response = requests.get(
        url,
        headers=HEADERS,
        timeout=30
    )

    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    article = soup.find("article", id="article-body")

    if article is None:
        return None

    section = soup.find(
        "section",
        id=lambda value: value and value.startswith("article-show-")
    )

    heading = section.find(["h1", "h2"]) if section else None

    title = heading.get_text(strip=True) if heading else "Title not found"

    content = article.get_text(separator="\n", strip=True)

    images = []

    for img in article.find_all("img"):
        image_url = img.get("src") or img.get("data-src")

        if image_url:
            images.append({
                "url": urljoin(url, image_url),
                "description": img.get("alt", "")
            })

    return {
        "title": title,
        "url": url,
        "content": content,
        "images": images
    }


def scrape_all_articles():
    article_urls = get_sitemap_urls()

    print("Total articles found:", len(article_urls))

    successful = 0
    skipped = 0
    failed = 0

    session = requests.Session()
    session.headers.update(HEADERS)

    for index, url in enumerate(article_urls[:100], start=1):

        # Extract the article ID from its URL
        article_id = url.split("/articles/")[1].split("-")[0]

        file_path = OUTPUT_FOLDER / f"{article_id}.json"

        # Skip articles already saved
        if file_path.exists():
            skipped += 1
            continue

        try:
            article_data = extract_article(url)

            if article_data is None:
                print(f"[{index}] Article content not found")
                failed += 1
                continue

            with open(file_path, "w", encoding="utf-8") as file:
                json.dump(
                    article_data,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

            successful += 1

            print(f"[{index}/{len(article_urls)}] Saved: {article_data['title']}")

        except requests.RequestException as error:
            failed += 1
            print(f"[{index}] Request failed: {error}")

        except Exception as error:
            failed += 1
            print(f"[{index}] Error: {error}")

        # Wait between requests
        time.sleep(1)

    session.close()

    print("\nSCRAPING COMPLETED")
    print("New articles saved:", successful)
    print("Already saved:", skipped)
    print("Failed:", failed)


if __name__ == "__main__":
    scrape_all_articles()
