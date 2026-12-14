import chromadb
import ollama
import json
import os
import uuid
from datetime import datetime

from sentence_transformers import SentenceTransformer

print("Loading embedding model...")
model = SentenceTransformer("all-MiniLM-L6-v2")

client = chromadb.PersistentClient(path="data/chroma_db")
collection = client.get_collection(
    name="brilliant_directories_articles"
)

    

def search_articles(question):
    question_embedding = model.encode(question).tolist()

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=3
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    context = ""
    sources = []
    seen_urls = set()

    print("\n--- RETRIEVED ARTICLES ---")

    for index, document in enumerate(documents):
        metadata = metadatas[index]

        title = metadata["title"]
        url = metadata["url"]

        if url not in seen_urls:
            seen_urls.add(url)

            sources.append({
                "title": title,
                "url": url
            })

        print("Article:", title)
        print("URL:", url)
        print("-" * 40)

        context += f"""
Article Title: {title}
Article URL: {url}
Article Content: {document}
"""
    print("\n--- FULL RETRIEVED CONTEXT ---")
    print(context)

    return context, sources






def ask_qwen_with_sources(question):

    context, sources = search_articles(question)

    # Safety check for explicitly unsupported features
    question_lower = question.lower()

    unsupported_phrases = [
        "not mentioned",
        "not listed",
        "not supported",
        "unsupported",
        "not available in the documentation"
    ]

    if any(phrase in question_lower for phrase in unsupported_phrases):

        return {
            "answer": "[NEEDS_HUMAN] I don't have enough information in the documentation to answer this question.",
            "sources": sources
        }

    prompt = f"""
You are a Brilliant Directories technical support assistant.

Answer the user's question using only the ARTICLE CONTEXT.

IMPORTANT RULES:
1. Use only information found in the article context.
2. Do not invent technical steps or settings.
3. If the context does not contain enough information, respond exactly:
[NEEDS_HUMAN] I don't have enough information in the documentation to answer this question.

ARTICLE CONTEXT:
{context}

USER QUESTION:
{question}

ANSWER:
"""

    response = ollama.chat(
        model="qwen2.5:1.5b",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    answer = response["message"]["content"]

    if "NEEDS_HUMAN" in answer.upper():
        answer = "[NEEDS_HUMAN] I don't have enough information in the documentation to answer this question."

    elif sources:
        answer += "\n\nSource: " + sources[0]["title"]
        answer += "\n" + sources[0]["url"]

    return {
        "answer": answer,
        "sources": sources
    }



def ask_qwen(question):
    result = ask_qwen_with_sources(question)
    return result["answer"]


    response = ollama.chat(
        model="qwen2.5:1.5b",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    return response["message"]["content"]







def save_escalation(question, answer):
    os.makedirs("data", exist_ok=True)

    escalation = {
        "id": str(uuid.uuid4()),
        "question": question,
        "answer": answer,
        "status": "pending_human_review",
        "reviewed_answer": None,
        "created_at": datetime.now().isoformat()
    }

    with open(
        "data/escalations.jsonl",
        "a",
        encoding="utf-8"
    ) as file:
        file.write(json.dumps(escalation) + "\n")

    print("\nHuman escalation saved successfully!")




if __name__ == "__main__":
    print("\nAI TECH CONSULTANT")
    print("Type 'exit' to stop.\n")

    while True:
        question = input("Customer: ")

        if question.lower() == "exit":
            print("Goodbye!")
            break

        try:
            answer = ask_qwen(question)

            print("\nAI Consultant:")
            print(answer)
            if (
                "[needs_human]" in answer.lower()
                or "not have enough information" in answer.lower()
                or "don't have enough information" in answer.lower()
         ):
             save_escalation(question, answer)

            print("\n" + "-" * 60)

        except Exception as error:
            print("Error:", error)
