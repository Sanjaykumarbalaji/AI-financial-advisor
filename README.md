# AI Financial Advisor (RAG-Based)

A production-ready web application that provides personalized financial advice using LangChain, FastAPI, and a RAG (Retrieval-Augmented Generation) architecture.

## Features
- **RAG Architecture**: Retrieves relevant financial knowledge from a local knowledge base.
- **Personalized Logic**: Analyzes age, income, goals, and risk appetite.
- **Premium UI**: Modern, glassmorphism-based web interface.
- **Compliance-First**: Includes mandatory disclaimers and avoids hallucinations by relying on retrieved context.

## Advanced Features
- **Agentic Reasoning**: Uses a LangChain Agent with tools to dynamically search the knowledge base.
- **Chat Memory**: Remembers user context across multiple requests using session-based history.
- **Structured JSON Output**: Leveraging OpenAI's `with_structured_output` for 100% schema reliability.
- **JWT Authentication**: Secure user registration and login flow.
- **Production Ready**: Optimized for Render/Railway with `Procfile` and dynamic port handling.

## Setup Instructions

### 1. Prerequisites
- Python 3.9+
- OpenAI API Key

### 2. Environment Configuration
Create a `.env` file:
```env
OPENAI_API_KEY=your_sk_...
SECRET_KEY=your_random_secret_for_jwt
```

### 3. Run Locally
```bash
pip install -r requirements.txt
python -m backend.main
```

## Deployment (Render/Railway)
1. Connect your GitHub repo.
2. Set Environment Variables (`OPENAI_API_KEY`, `SECRET_KEY`).
3. The `Procfile` will automatically handle the startup.

## Project Structure
- `backend/`: FastAPI application and LangChain engine.
  - `data/`: Contains the financial knowledge base (txt).
  - `engine.py`: The RAG orchestration layer.
  - `main.py`: API endpoints and static file serving.
- `frontend/`: Modern web UI files.
- `requirements.txt`: Python package dependencies.
