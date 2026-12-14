import json
import os


from fastapi import FastAPI
from pydantic import BaseModel

from chatbot import ask_qwen_with_sources, save_escalation

app = FastAPI(
    title="AI Tech Consultant API",
    description="Brilliant Directories Knowledge Brain",
    version="1.0"
)


class ChatRequest(BaseModel):
    question: str

class ReviewRequest(BaseModel):
    reviewed_answer: str

@app.get("/")
def home():
    return {
        "message": "AI Tech Consultant API is running!"
    }


@app.post("/chat")
def chat(request: ChatRequest):
    result = ask_qwen_with_sources(request.question)

    answer = result["answer"]
    sources = result["sources"]

    needs_human = "[needs_human]" in answer.lower()

    if needs_human:
        save_escalation(request.question, answer)

    return {
        "question": request.question,
        "answer": answer,
        "sources": sources,
        "needs_human": needs_human
    }




@app.get("/escalations")
def get_escalations():
    file_path = "data/escalations.jsonl"

    if not os.path.exists(file_path):
        return {
            "total": 0,
            "escalations": []
        }

    with open(file_path, "r", encoding="utf-8") as file:
        escalations = [
            json.loads(line)
            for line in file
            if line.strip()
        ]

    return {
        "total": len(escalations),
        "escalations": escalations
    }


@app.post("/escalations/{escalation_id}/review")
def review_escalation(
    escalation_id: str,
    request: ReviewRequest
):
    file_path = "data/escalations.jsonl"

    if not os.path.exists(file_path):
        return {"message": "Escalation file not found"}

    escalations = []

    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                escalations.append(json.loads(line))

    found = False

    for escalation in escalations:
        if escalation["id"] == escalation_id:
            escalation["reviewed_answer"] = request.reviewed_answer
            escalation["status"] = "approved"
            found = True
            break

    if not found:
        return {"message": "Escalation not found"}

    with open(file_path, "w", encoding="utf-8") as file:
        for escalation in escalations:
            file.write(json.dumps(escalation) + "\n")

    return {
        "message": "Escalation reviewed successfully",
        "escalation_id": escalation_id,
        "status": "approved"
    }
