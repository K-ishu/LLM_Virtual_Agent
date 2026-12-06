"""Verify improved prompts reach the LLM client."""

import json
from types import SimpleNamespace
import pytest

from app.assistant_core import (
    review_requirements,
    generate_test_cases,
)

REQ = (
    "FR-1: The system shall allow registered users "
    "to retrieve their own documents securely."
)


class CapturingClient:

    def __init__(self, payload):
        self.payload = payload
        self.requests = []

    def chat(self, *args, **kwargs):
        self.requests.append((args, kwargs))

        return SimpleNamespace(
            text=json.dumps(self.payload),
            provider="replay",
            model="test-model"
        )


@pytest.mark.parametrize("function, marker", [
    (
        review_requirements,
        "Review quality rules (V4.4)"
    ),
    (
        generate_test_cases,
        "Test quality rules (V4.4)"
    ),
])
def test_improved_prompt_reaches_client(
    function, marker, monkeypatch
):
    monkeypatch.setenv("LLM_PROVIDER", "mock")

    payload = function(
        REQ, use_context=False
    )

    payload.pop("metadata")

    client = CapturingClient(payload)

    result = function(
        REQ,
        client=client,
        use_context=False
    )

    assert len(client.requests) == 1
    assert marker in repr(client.requests[0])
    assert REQ in repr(client.requests[0])
    assert result["metadata"]["provider"] == "replay"
