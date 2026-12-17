from jobbradarn import llm


class FakeResponse:
    def raise_for_status(self):
        pass

    def json(self):
        return {"message": {"content": "Hej från låtsas-AI"}}


def test_ask_returns_the_answer_text(monkeypatch):
    sent = {}

    def fake_post(url, json, timeout):
        sent["url"] = url
        sent["json"] = json
        return FakeResponse()

    monkeypatch.setattr(llm.httpx, "post", fake_post)

    answer = llm.ask("Vad är RAG?")

    assert answer == "Hej från låtsas-AI"
    assert sent["json"]["messages"][0]["content"] == "Vad är RAG?"
    assert sent["json"]["model"] == llm.MODEL
    assert sent["json"]["options"]["temperature"] == 0
