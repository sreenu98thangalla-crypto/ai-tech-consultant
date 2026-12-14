# AI Tech Consultant

## Project Overview

AI Tech Consultant is an AI-assisted support and project consulting prototype designed to help a technology company automate customer support, answer product questions, and convert customer meeting requirements into a preliminary Scope of Work (SOW).

The project contains three components.

## 1. Knowledge Brain

- Scrapes Brilliant Directories support documentation.
- Stores article content in a ChromaDB vector database.
- Uses Retrieval-Augmented Generation (RAG) to answer questions.
- Provides source article links.
- Exposes a FastAPI endpoint for other components.
- Supports human escalation for questions that cannot be answered confidently.

## 2. Inbox Agent

- Reads customer email data from a sample JSON file.
- Classifies customer queries.
- Retrieves answers from the Knowledge Brain API.
- Generates customer email drafts.
- Supports human editing and approval.
- Tracks approval history and basic human feedback.

## 3. Meeting to Scope of Work

- Reads a sample customer meeting transcript.
- Extracts predefined customer requirements.
- Checks requirements against the Knowledge Brain API.
- Generates a preliminary Scope of Work report.
- Includes preliminary development time estimates.
- Flags requirements for human review.

## Technology Stack

- Python
- FastAPI
- Node/HTTP requests through Python Requests
- ChromaDB
- Sentence Transformers
- Ollama – Qwen 2.5 1.5B
- JSON
- VS Code

## Project Structure

- `knowledge-brain/` – documentation scraping, vector database and API.
- `inbox-agent/` – customer email drafting and approval workflow.
- `meeting-to-sow/` – meeting transcript processing and SOW generation.

## How to Run

Start the Knowledge Brain API first:

```powershell
cd knowledge-brain
.\venv\Scripts\Activate.ps1
python -m uvicorn api:app --reload
```

Open the API documentation:

`http://127.0.0.1:8000/docs`

Run the Inbox Agent in a second terminal:

```powershell
cd inbox-agent
.\venv\Scripts\Activate.ps1
python inbox_agent.py
```

Run Meeting to SOW in a third terminal:

```powershell
cd meeting-to-sow
..\knowledge-brain\venv\Scripts\Activate.ps1
python meeting_to_sow.py
```

## Current Limitations

This is a prototype. It currently uses sample customer data and predefined requirements in the meeting-to-SOW component. Email sending is not connected to a live inbox. Autonomous email sending, comprehensive evaluations, complete documentation ingestion, and several advanced workflow requirements remain incomplete. Generated answers and estimates require human verification.

## Human Review

Human approval is important before customer-facing responses or project estimates are used.