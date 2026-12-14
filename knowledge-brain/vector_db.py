
import json
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

# Folders
ARTICLES_FOLDER = Path("data/articles")
DB_FOLDER = "data/chroma_db"

# Load embedding model
print("Loading embedding model...")

model = SentenceTransformer("all-MiniLM-L6-v2")

# Create ChromaDB database
client = chromadb.PersistentClient(path=DB_FOLDER)

collection = client.get_or_create_collection(
    name="brilliant_directories_articles"
)


def split_text(text, chunk_size=800, overlap=120):
    """Split article text into smaller overlapping sections."""

    chunks = []

    start = 0

    while start < len(text):
        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def build_knowledge_base():

    article_files = list(ARTICLES_FOLDER.glob("*.json"))

    print("Total article files:", len(article_files))

    total_chunks = 0

    for file_path in article_files:

        try:
            with open(file_path, "r", encoding="utf-8") as file:
                article = json.load(file)

            title = article.get("title", "Unknown")
            url = article.get("url", "")
            content = article.get("content", "")

            if not content.strip():
                continue

            chunks = split_text(content)

            embeddings = model.encode(chunks).tolist()

            ids = [
                f"{file_path.stem}_{index}"
                for index in range(len(chunks))
            ]

            metadatas = [
                {
                    "title": title,
                    "url": url,
                    "chunk_index": index
                }
                for index in range(len(chunks))
            ]

            collection.upsert(
                ids=ids,
                documents=chunks,
                embeddings=embeddings,
                metadatas=metadatas
            )

            total_chunks += len(chunks)

            print("Processed:", title)

        except Exception as error:
            print("Error processing", file_path.name, error)

    print("\nKNOWLEDGE BASE CREATED!")
    print("Articles found:", len(article_files))
    print("Chunks processed:", total_chunks)
    print("Total chunks in database:", collection.count())












def update_article_in_knowledge_base(article_data, article_id):

    title = article_data.get("title", "Unknown")
    url = article_data.get("url", "")
    content = article_data.get("content", "")

    if not url:
        print("Article URL is missing!")
        return

    # Remove old chunks belonging to this article
    collection.delete(
        where={"url": url}
    )

    if not content.strip():
        print("Article has no content:", title)
        return

    # Split article content
    chunks = split_text(content)

    # Create embeddings
    embeddings = model.encode(chunks).tolist()

    # Create unique IDs
    ids = [
        f"{article_id}_{index}"
        for index in range(len(chunks))
    ]

    # Create metadata
    metadatas = [
        {
            "title": title,
            "url": url,
            "chunk_index": index
        }
        for index in range(len(chunks))
    ]

    # Insert updated chunks into ChromaDB
    collection.upsert(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print("Knowledge database updated:", title)
















if __name__ == "__main__":
    build_knowledge_base()
