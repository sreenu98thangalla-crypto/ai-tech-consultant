import requests
import xml.etree.ElementTree as ET
import json
import os
from datetime import datetime

import time
from scrape_articles import extract_article
from vector_db import update_article_in_knowledge_base

SITEMAP_URL = "https://support.brilliantdirectories.com/support/sitemap.xml"

ARTICLES_FOLDER = "data/articles"
SNAPSHOT_FILE = "data/sitemap_snapshot.json"
UNAVAILABLE_FILE = "data/unavailable_articles.json"

os.makedirs(ARTICLES_FOLDER, exist_ok=True)




def get_sitemap_articles():
    response = requests.get(SITEMAP_URL, timeout=30)
    response.raise_for_status()

    root = ET.fromstring(response.content)

    articles = {}

    for url_element in root.findall(
        ".//{http://www.sitemaps.org/schemas/sitemap/0.9}url"
    ):
        loc = url_element.find(
            "{http://www.sitemaps.org/schemas/sitemap/0.9}loc"
        )

        lastmod = url_element.find(
            "{http://www.sitemaps.org/schemas/sitemap/0.9}lastmod"
        )

        if loc is not None and loc.text:
            url = loc.text.strip()

            if "/support/solutions/articles/" in url:
                articles[url] = (
                    lastmod.text.strip()
                    if lastmod is not None and lastmod.text
                    else None
                )

    return articles






def get_saved_article_urls():
    saved_urls = set()

    for filename in os.listdir(ARTICLES_FOLDER):
        if filename.endswith(".json"):
            file_path = os.path.join(ARTICLES_FOLDER, filename)

            try:
                with open(file_path, "r", encoding="utf-8") as file:
                    article = json.load(file)

                url = article.get("url")

                if url:
                    saved_urls.add(url)

            except Exception as error:
                print("Error reading", filename, error)

    return saved_urls


def get_unavailable_article_urls():
    if not os.path.exists(UNAVAILABLE_FILE):
        return set()

    with open(UNAVAILABLE_FILE, "r", encoding="utf-8") as file:
        urls = json.load(file)

    return set(urls)







def check_sitemap_changes():
    current_articles = get_sitemap_articles()

    # Read previous snapshot
    if os.path.exists(SNAPSHOT_FILE):
        with open(SNAPSHOT_FILE, "r", encoding="utf-8") as file:
            previous_articles = json.load(file)
    else:
        previous_articles = {}

    # Find new articles
    new_articles = set(current_articles) - set(previous_articles)

    # Find modified articles
    updated_articles = []

    for url, lastmod in current_articles.items():
        if url in previous_articles:
            if lastmod != previous_articles[url]:
                updated_articles.append(url)

    # Find articles missing locally
    saved_urls = get_saved_article_urls()
    unavailable_urls = get_unavailable_article_urls()

    missing_articles = (
    set(current_articles)
    - saved_urls
    - unavailable_urls
)

    # Prioritize new and modified articles
    changed_articles = new_articles | set(updated_articles)

    articles_to_download = (
        sorted(changed_articles)
        + sorted(missing_articles - changed_articles)
    )

    # Download maximum 20 articles per run
    articles_to_download = articles_to_download[:20]

    all_changes_selected = changed_articles.issubset(
        set(articles_to_download)
    )

    print("New articles:", len(new_articles))
    print("Updated articles:", len(updated_articles))
    print("Missing local articles:", len(missing_articles))
    print("Articles selected for download:", len(articles_to_download))

    # Track download failures
    failed = 0

    # Download and update articles
    for index, url in enumerate(articles_to_download, start=1):
        try:
            article_data = extract_article(url)

            if article_data is None:
                print("Article content not found:", url)
                failed += 1
                continue

            article_id = url.split("/articles/")[1].split("-")[0]

            file_path = os.path.join(
                ARTICLES_FOLDER,
                article_id + ".json"
            )

            with open(file_path, "w", encoding="utf-8") as file:
                json.dump(
                    article_data,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

            print("Article saved:", article_data["title"])

            # Update ChromaDB
            update_article_in_knowledge_base(
                article_data,
                article_id
            )

        except requests.HTTPError as error:
            print("Failed to download:", url)
            print("Error:", error)

            if error.response is not None and error.response.status_code == 404:
                unavailable_urls.add(url)

                with open(UNAVAILABLE_FILE, "w", encoding="utf-8") as file:
                    json.dump(sorted(unavailable_urls), file, indent=4)

                print("Article marked as unavailable.")

            else:
                failed += 1

        except Exception as error:
            print("Failed to download:", url)
            print("Error:", error)
            failed += 1

        time.sleep(1)

    # Save snapshot only when all changed articles are processed
    if failed == 0 and all_changes_selected:
        with open(SNAPSHOT_FILE, "w", encoding="utf-8") as file:
            json.dump(current_articles, file, indent=4)

        print("Sitemap snapshot updated successfully!")

    else:
        print("Some downloads failed or changes remain.")
        print("Sitemap snapshot was not updated.")



if __name__ == "__main__":
    check_sitemap_changes()