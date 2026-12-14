# AI Tech Consultant – System Design

## 1. Architecture Overview

The AI Tech Consultant prototype contains three independent components connected through the Knowledge Brain API.

The three components are:

1. Knowledge Brain
2. Inbox Agent
3. Meeting to Scope of Work

The Knowledge Brain acts as the central knowledge service.

## 2. Knowledge Brain Architecture

### Purpose

The Knowledge Brain retrieves information from Brilliant Directories support documentation and generates answers using Retrieval-Augmented Generation (RAG).

### Workflow

1. Retrieve article URLs from the support sitemap.
2. Download and extract article content.
3. Store extracted articles as JSON files.
4. Split article content into smaller text chunks.
5. Generate embeddings using Sentence Transformers.
6. Store embeddings in ChromaDB.
7. Retrieve relevant chunks for a customer question.
8. Send retrieved information to the language model.
9. Return the answer with source references.

### Technologies

- Python
- Requests
- BeautifulSoup
- Sentence Transformers
- ChromaDB
- FastAPI
- Ollama with Qwen 2.5 1.5B

### Human Escalation

When the system identifies that it cannot answer a question confidently, it can mark the question for human review.

The API provides endpoints for viewing escalations and submitting reviewed answers.

## 3. Inbox Agent Architecture

### Purpose

The Inbox Agent automates the preparation of customer support email replies.

### Workflow

1. Read customer email information from a JSON file.
2. Identify the email category.
3. Send the customer question to the Knowledge Brain API.
4. Receive the answer and source links.
5. Generate an email draft.
6. Save the draft to a JSON file.
7. Allow a human to edit or approve the draft.
8. Record feedback and update approval tracking.

### Learning and Approval

The prototype stores human corrections and basic approval history.

It tracks consecutive approvals for each email category. However, actual autonomous email sending and automatic quality-based revocation are not yet implemented.

## 4. Meeting to Scope of Work Architecture

### Purpose

This component converts a sample customer meeting transcript into a preliminary Scope of Work report.

### Workflow

1. Read the meeting transcript.
2. Extract predefined customer requirements.
3. Send each requirement to the Knowledge Brain API.
4. Retrieve relevant documentation answers.
5. Classify results for human review.
6. Identify requirements that need further technical investigation.
7. Generate a preliminary SOW.
8. Include development task estimates.

### Current Limitations

Requirement extraction and development estimates are currently predefined in Python code. The system does not yet implement a complete multi-agent workflow, meeting-to-meeting comparison, cost calculation, or client-ready proposal generation.

## 5. Data Flow Between Components

The Knowledge Brain provides the shared knowledge service.

- The Inbox Agent sends customer questions to the Knowledge Brain.
- Meeting to SOW sends project requirements to the Knowledge Brain.
- Both components receive answers and source references through the FastAPI endpoint.

## 6. Human-in-the-Loop Design

Human review is used to reduce incorrect or unsupported outputs.

- Customer email drafts require human approval.
- Unanswered support questions can be escalated.
- SOW requirements and estimates require technical review.

## 7. Future Improvements

- Complete documentation ingestion and image understanding.
- Improve retrieval accuracy and unknown-answer detection.
- Connect the Inbox Agent to a real email service.
- Implement safe autonomous sending and quality monitoring.
- Implement AI-based requirement extraction.
- Add multiple consulting agents.
- Add hourly estimates and project cost calculations.
- Support follow-up meeting comparisons.
- Add comprehensive automated evaluations.