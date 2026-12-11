# Intelligent LLM Router

A rule-based routing service that sends each chat request to either a cheap "light" model or a more capable "powerful" model. Requests are scored for complexity from keyword signals, greetings and length, and an LLM classifier is available for ambiguous cases. Model calls go through OpenRouter.

## Endpoints
- `POST /chat` - route a message and return the model's reply
- `GET /health` - health check

## Configuration
Create a `.env` file:
```
OPENROUTER_API_KEY=your_key_here
LIGHT_MODEL=your_light_model
POWERFUL_MODEL=your_powerful_model
```

## Getting started
Requires Python 3.14 or newer.
```bash
uv sync
uv run uvicorn app.main:app --reload
```

## Project structure
- `app/routing/` - rule-based router and classifier
- `app/services/` - LLM client
- `app/api/` - routes
- `app/core/` - settings
