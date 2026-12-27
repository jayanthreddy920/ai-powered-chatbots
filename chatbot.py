"""Small supervised intent classifier for an e-commerce support demo."""

import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression


class Chatbot:
    def __init__(self, data_path=None, min_confidence=0.25):
        path = Path(data_path) if data_path else Path(__file__).parent / "data" / "intents.json"
        intents = json.loads(path.read_text(encoding="utf-8"))
        self.responses = {intent["name"]: intent["response"] for intent in intents}
        texts = [example for intent in intents for example in intent["examples"]]
        labels = [intent["name"] for intent in intents for _ in intent["examples"]]
        self.model = make_pipeline(
            TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True),
            LogisticRegression(max_iter=1000, random_state=42),
        )
        self.model.fit(texts, labels)
        self.min_confidence = min_confidence

    def reply(self, message):
        probabilities = self.model.predict_proba([message])[0]
        index = int(probabilities.argmax())
        confidence = float(probabilities[index])
        intent = str(self.model.classes_[index])
        if confidence < self.min_confidence:
            return {
                "intent": "fallback",
                "confidence": round(confidence, 4),
                "response": "Could you rephrase your question about orders, returns, shipping, or products?",
            }
        return {"intent": intent, "confidence": round(confidence, 4), "response": self.responses[intent]}
