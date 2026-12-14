
import requests
import xml.etree.ElementTree as ET

SITEMAP_URL = "https://support.brilliantdirectories.com/support/sitemap.xml"

def get_sitemap_urls():
    headers = {
        "User-Agent": "AI-Tech-Consultant-KnowledgeBrain/1.0"
    }

    response = requests.get(
        SITEMAP_URL,
        headers=headers,
        timeout=30
    )

    response.raise_for_status()

    root = ET.fromstring(response.content)

    urls = []

    for element in root.iter():
        if element.tag.endswith("loc") and element.text:
            urls.append(element.text.strip())

    article_urls = [
        url for url in urls
        if "/support/solutions/articles/" in url
    ]

    return article_urls


if __name__ == "__main__":
    article_urls = get_sitemap_urls()

    print("Total articles found:", len(article_urls))
