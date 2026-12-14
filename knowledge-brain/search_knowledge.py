
import chromadb
from sentence_transformers import SentenceTransformer

# Load embedding model
print("Loading embedding model...")

model = SentenceTransformer("all-MiniLM-L6-v2")

# Connect to existing ChromaDB
client = chromadb.PersistentClient(path="data/chroma_db")

collection = client.get_collection(
    name="brilliant_directories_articles"
)


def search_articles(question):

    # Convert customer question into an embedding
    question_embedding = model.encode(question).tolist()

    # Search for the 3 most relevant article chunks
    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=3
    )

    print("\nCUSTOMER QUESTION:")
    print(question)

    print("\nRELEVANT ARTICLES:\n")

    for index, document in enumerate(results["documents"][0]):

        metadata = results["metadatas"][0][index]

        print("Result:", index + 1)
        print("Title:", metadata["title"])
        print("Source:", metadata["url"])
        print("Relevant content:")
        print(document)
        print("-" * 60)


if __name__ == "__main__":

    question = "How can I connect my domain name to my website?"

    search_articles(question)
