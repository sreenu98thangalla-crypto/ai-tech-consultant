
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

ARTICLE_URL = "https://support.brilliantdirectories.com/support/solutions/articles/12000065940-guide-1-how-to-connect-a-live-domain-name"

response = requests.get(ARTICLE_URL, timeout=30)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

# Find the article section
article = soup.find("article", id="article-body")

if article is None:
    print("Article content not found!")
else:
    # Extract article title
    section = soup.find("section", id="article-show-12000065940")
    heading = section.find(["h1", "h2"]) if section else None

    title = heading.get_text(strip=True) if heading else "Title not found"

    # Extract article text
    article_text = article.get_text(separator="\n", strip=True)

    # Extract article images only
    images = []

    for img in article.find_all("img"):
        image_url = img.get("src")
        image_alt = img.get("alt", "")

        if image_url:
            image_url = urljoin(ARTICLE_URL, image_url)

            images.append({
                "url": image_url,
                "alt": image_alt
            })

    print("ARTICLE TITLE:")
    print(title)

    print("\nARTICLE CONTENT:")
    print(article_text)

    print("\nARTICLE IMAGES:")

    for image in images:
        print("Image URL:", image["url"])
        print("Image description:", image["alt"])
        print("-" * 40)
