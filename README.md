# AI-Powered E-commerce Chatbot

A Python chatbot demo that classifies customer messages into intents and returns a response through a Flask REST API. Optional adapters accept Telegram and Slack message payloads.

## Features

- Supervised intent classification with TF-IDF and scikit-learn logistic regression
- Editable labeled examples and responses in `data/intents.json`
- REST endpoints for chat and health checks
- Telegram and Slack response adapters
- Automated tests with pytest

## Reported project results

The following figures were supplied for the original project. This demonstration uses a small synthetic training set and does not reproduce or independently verify those results.

| Measure | Reported result |
| --- | --- |
| User queries automated | 85% |
| Response time reduction | 40% |
| Intent classification accuracy | 92% |
| Positive user ratings | 70%+ |

## Run locally

Use Python 3.10 or newer.

```bash
python -m venv .venv
```

Activate the virtual environment before installing dependencies. On Windows PowerShell use `.\.venv\Scripts\Activate.ps1`. On macOS or Linux use `source .venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
python app.py
```

The API listens on `http://127.0.0.1:5000`.

## Try the API

Send a POST request to `/chat` with JSON such as

```json
{"message": "Where is my order?"}
```

The response includes `intent`, `confidence`, and `response`. Use `GET /health` for a basic status check.

## Messaging adapters

The `/telegram` and `/slack` endpoints accept platform event payloads. Set `TELEGRAM_BOT_TOKEN` or `SLACK_BOT_TOKEN` in the process environment to enable outgoing replies for the corresponding adapter. The adapters are examples and have not been tested against live messaging services. The Flask development server is intended for local use.

## Tests

```bash
python -m pytest
```

## Project layout

```text
app.py                  Flask API and messaging adapters
chatbot.py              Intent model and response selection
data/intents.json       Labeled examples and responses
tests/test_chatbot.py   Local tests
```

Add examples to the JSON file to expand the supported intents. The model trains when the application starts.
