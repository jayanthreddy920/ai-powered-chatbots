from app import create_app
from chatbot import Chatbot


def test_known_intent():
    result = Chatbot().reply("where is my order")
    assert result["intent"] == "order_status"
    assert 0 <= result["confidence"] <= 1


def test_unknown_message_falls_back():
    assert Chatbot().reply("zzzzqqqq")["intent"] == "fallback"


def test_chat_endpoint():
    client = create_app().test_client()
    response = client.post("/chat", json={"message": "how do I return an item"})
    assert response.status_code == 200
    assert response.json["intent"] == "returns"


def test_invalid_message():
    client = create_app().test_client()
    assert client.post("/chat", json={"message": ""}).status_code == 400
    assert client.post("/chat", json=[]).status_code == 400


def test_health():
    assert create_app().test_client().get("/health").json == {"status": "ok"}
