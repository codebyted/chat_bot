from pathlib import Path

import openai
import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "streamlit_app.py")


class FakeOpenAI:
    """Stands in for openai.OpenAI: records requests and streams a canned reply."""

    calls = []
    error = None

    def __init__(self, api_key):
        self.api_key = api_key
        self.chat = self
        self.completions = self

    def create(self, **kwargs):
        FakeOpenAI.calls.append(kwargs)
        if FakeOpenAI.error:
            raise FakeOpenAI.error
        return iter(["Hello", " there!"])


@pytest.fixture(autouse=True)
def fake_openai(monkeypatch):
    FakeOpenAI.calls = []
    FakeOpenAI.error = None
    monkeypatch.setattr(openai, "OpenAI", FakeOpenAI)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_MODEL", raising=False)


def run_app():
    return AppTest.from_file(APP, default_timeout=30).run()


def test_asks_for_a_key_when_none_is_set():
    at = run_app()

    assert at.text_input[0].label == "OpenAI API Key"
    assert "add your OpenAI API key" in at.info[0].value
    assert len(at.chat_input) == 0


def test_uses_the_key_from_the_environment(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")

    at = run_app()

    assert len(at.text_input) == 0
    assert len(at.chat_input) == 1


def test_streams_the_reply_and_keeps_the_conversation(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    at = run_app()

    at.chat_input[0].set_value("Hi").run()
    at.chat_input[0].set_value("And again").run()

    assert not at.exception
    assert [m["content"] for m in at.session_state.messages] == [
        "Hi", "Hello there!", "And again", "Hello there!",
    ]
    last = FakeOpenAI.calls[-1]
    assert last["model"] == "gpt-4o-mini"
    assert [m["content"] for m in last["messages"]] == ["Hi", "Hello there!", "And again"]


def test_model_can_be_changed(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.setenv("OPENAI_MODEL", "gpt-4.1")
    at = run_app()

    at.chat_input[0].set_value("Hi").run()

    assert FakeOpenAI.calls[0]["model"] == "gpt-4.1"


def test_api_errors_are_shown_without_a_traceback(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-wrong")
    FakeOpenAI.error = openai.OpenAIError("Incorrect API key provided")
    at = run_app()

    at.chat_input[0].set_value("Hi").run()

    assert not at.exception
    assert "Incorrect API key provided" in at.error[0].value
    assert at.session_state.messages == []


def test_clear_chat(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    at = run_app()
    at.chat_input[0].set_value("Hi").run()

    at.sidebar.button[0].click().run()

    assert at.session_state.messages == []
