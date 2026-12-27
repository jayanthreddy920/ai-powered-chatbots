"""Flask REST API and optional messaging adapters for the chatbot demo."""

import os

import requests
from flask import Flask, jsonify, request

from chatbot import Chatbot


def create_app(bot=None):
    app = Flask(__name__)
    bot = bot or Chatbot()

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.post("/chat")
    def chat():
        data = request.get_json(silent=True)
        message = data.get("message") if isinstance(data, dict) else None
        if not isinstance(message, str) or not message.strip():
            return jsonify(error="Provide a non-empty message string."), 400
        return jsonify(bot.reply(message.strip()))

    @app.post("/telegram")
    def telegram():
        token = os.getenv("TELEGRAM_BOT_TOKEN")
        if not token:
            return jsonify(error="Telegram integration is not configured."), 503
        update = request.get_json(silent=True) or {}
        message = update.get("message", {})
        chat_id = message.get("chat", {}).get("id")
        text = message.get("text")
        if chat_id is None or not isinstance(text, str) or not text.strip():
            return jsonify(ok=True)
        reply = bot.reply(text)["response"]
        try:
            response = requests.post(
                f"https://api.telegram.org/bot{token}/sendMessage",
                json={"chat_id": chat_id, "text": reply},
                timeout=10,
            )
            response.raise_for_status()
        except requests.RequestException:
            return jsonify(error="Telegram delivery failed."), 502
        return jsonify(ok=True)

    @app.post("/slack")
    def slack():
        data = request.get_json(silent=True) or {}
        if data.get("type") == "url_verification":
            return jsonify(challenge=data.get("challenge"))
        event = data.get("event", {})
        if event.get("type") != "message" or event.get("bot_id") or event.get("subtype"):
            return jsonify(ok=True)
        text, channel = event.get("text"), event.get("channel")
        if not isinstance(text, str) or not text.strip() or not channel:
            return jsonify(ok=True)
        token = os.getenv("SLACK_BOT_TOKEN")
        if not token:
            return jsonify(error="Slack integration is not configured."), 503
        try:
            response = requests.post(
                "https://slack.com/api/chat.postMessage",
                headers={"Authorization": f"Bearer {token}"},
                json={"channel": channel, "text": bot.reply(text)["response"]},
                timeout=10,
            )
            response.raise_for_status()
            if not response.json().get("ok"):
                return jsonify(error="Slack delivery failed."), 502
        except (requests.RequestException, ValueError):
            return jsonify(error="Slack delivery failed."), 502
        return jsonify(ok=True)

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000)
