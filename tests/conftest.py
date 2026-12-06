"""Isolate regression tests from live LLM providers."""

import pytest
import openai


@pytest.fixture(autouse=True)
def isolate_llm_provider(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "mock")
    monkeypatch.setenv("OPENAI_API_KEY", "")

    def blocked_provider(*args, **kwargs):
        raise AssertionError(
            "Real OpenAI-compatible provider calls are blocked during tests."
        )

    monkeypatch.setattr(openai, "OpenAI", blocked_provider)
