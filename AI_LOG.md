# AI Development Log

## Project: AI Tech Consultant

### AI Tools and Models

- Visual Studio Code was used as the development environment.
- Ollama was used to run the Qwen 2.5 1.5B language model locally.
- Sentence Transformers was used to generate text embeddings.
- ChatGPT was used as a development assistant for explanations, debugging guidance, code suggestions, and project planning.

### Development Approach

The project was developed incrementally across three components.

**1. Knowledge Brain**

- Implemented documentation scraping.
- Created a vector database using ChromaDB.
- Integrated a Retrieval-Augmented Generation workflow.
- Built a FastAPI service.
- Added basic human escalation functionality.

**2. Inbox Agent**

- Implemented sample email reading.
- Added basic email classification.
- Connected the agent to the Knowledge Brain API.
- Implemented email draft generation and saving.
- Added human editing, approval tracking, and basic feedback storage.

**3. Meeting to Scope of Work**

- Implemented sample meeting transcript reading.
- Added predefined requirement extraction.
- Connected requirements to the Knowledge Brain API.
- Generated a preliminary Scope of Work report.
- Added preliminary development time estimates.

### AI Assistance

AI assistance was used to understand programming concepts, troubleshoot errors, improve Python functions, and develop the three project workflows.

Code suggestions were reviewed and tested during development.

### Model Selection and Limitations

Qwen 2.5 1.5B was selected for local development because it could run through Ollama without requiring a paid API.

A Claude model was not integrated into the current prototype because the available Anthropic API account returned a credit-balance error.

A proper comparison between multiple language models has not yet been completed.

### Remaining Work

- Claude integration and model comparison.
- More comprehensive evaluation datasets.
- Better answer accuracy and hallucination prevention.
- Full email integration and autonomous sending.
- Multi-agent meeting analysis.
- Improved project documentation and automated testing.