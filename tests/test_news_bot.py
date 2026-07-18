from datetime import datetime, timezone
from types import SimpleNamespace

import news_bot


def test_clean_text_removes_html_and_normalizes_spaces():
    assert news_bot.clean_text("<p>Ciao&nbsp;   mondo</p>") == "Ciao mondo"


def test_fetch_articles_filters_old_and_duplicate_entries(monkeypatch):
    recent = datetime.now(timezone.utc).timetuple()
    entries = [
        SimpleNamespace(title="Notizia uno", link="https://example.com/1", summary="Testo", published_parsed=recent),
        SimpleNamespace(title="Notizia uno", link="https://example.com/duplicate", summary="Testo", published_parsed=recent),
        SimpleNamespace(title="Notizia due", link="https://example.com/2", summary="Testo", published_parsed=recent),
    ]
    monkeypatch.setattr(news_bot.feedparser, "parse", lambda *args, **kwargs: SimpleNamespace(bozo=False, entries=entries))

    articles = news_bot.fetch_articles(["https://feed.example"], hours=36, limit=10)

    assert [item.title for item in articles] == ["Notizia uno", "Notizia due"]


def test_compose_message_never_exceeds_telegram_limit():
    articles = [news_bot.Article("Titolo " + "x" * 5000, "https://example.com")]
    message = news_bot.compose_message("Riepilogo", articles)
    assert len(message) == news_bot.TELEGRAM_LIMIT


def test_summarize_uses_gemini(monkeypatch):
    calls = []
    state = SimpleNamespace(client_closed=False)

    class FakeModels:
        def generate_content(self, **kwargs):
            assert not state.client_closed
            calls.append(kwargs)
            return SimpleNamespace(text="  Buongiorno!  ")

    class FakeClient:
        def __init__(self):
            self.models = FakeModels()

        def __del__(self):
            state.client_closed = True

    monkeypatch.setattr(news_bot.genai, "Client", FakeClient)

    result = news_bot.summarize([news_bot.Article("Titolo", "https://example.com", "Testo")], "gemini-test")

    assert result == "Buongiorno!"
    assert calls[0]["model"] == "gemini-test"
    assert "Titolo" in calls[0]["contents"]


def test_send_telegram_calls_bot_api(monkeypatch):
    response = SimpleNamespace(raise_for_status=lambda: None, json=lambda: {"ok": True})
    calls = []
    monkeypatch.setattr(news_bot.requests, "post", lambda *args, **kwargs: calls.append((args, kwargs)) or response)

    news_bot.send_telegram("token", "42", "ciao")

    assert calls[0][0][0].endswith("/bottoken/sendMessage")
    assert calls[0][1]["json"]["chat_id"] == "42"
