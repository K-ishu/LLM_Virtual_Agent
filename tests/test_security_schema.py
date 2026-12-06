"""Regression tests for security output validation."""

import json
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.assistant_core import (
    generate_attack_scenarios,
    _extract_json,
)

BRIEF = (
    "Build a secure healthcare platform for patients "
    "to book appointments and upload medical documents."
)

REQUIREMENTS = "FR-1: Protect patient medical documents."


def valid_payload():
    return {
        "threat_model_assumptions": [
            "The application stores medical documents."
        ],
        "attack_scenarios": [{
            "id": "AS-1",
            "title": "Unauthorized access",
            "asset_at_risk": "Medical documents",
            "threat_actor": "Unauthorized user",
            "scenario": "Access to another patient's records.",
            "impact": "high",
            "likelihood": "medium",
            "mitigations": ["Enforce ownership checks."],
            "validation_tests": ["Verify access is denied."]
        }],
        "unsafe_scenarios": [{
            "id": "US-1",
            "title": "Data exposure",
            "scenario": "Private documents are exposed.",
            "affected_users": ["Patients"],
            "harm": "Loss of privacy",
            "mitigations": ["Restrict document access."],
            "validation_tests": ["Verify access permissions."]
        }],
        "residual_risks": ["Insider misuse"]
    }


class ReplayClient:
    def __init__(self, raw):
        self.raw = raw

    def chat(self, *args, **kwargs):
        return SimpleNamespace(
            text=self.raw,
            provider="replay",
            model="test-model"
        )


def run_security(payload):
    return generate_attack_scenarios(
        BRIEF,
        REQUIREMENTS,
        client=ReplayClient(json.dumps(payload))
    )


def test_valid_security_output():
    result = run_security(valid_payload())
    assert result["attack_scenarios"]
    assert result["unsafe_scenarios"]
    assert result["metadata"]["provider"] == "replay"


@pytest.mark.parametrize("field", [
    "unsafe_scenarios",
    "residual_risks",
])
def test_missing_required_fields(field):
    payload = valid_payload()
    del payload[field]

    with pytest.raises(ValidationError):
        run_security(payload)


def test_wrong_data_type():
    payload = valid_payload()
    payload["attack_scenarios"] = "invalid"

    with pytest.raises(ValidationError):
        run_security(payload)


def test_empty_mitigations():
    payload = valid_payload()
    payload["attack_scenarios"][0]["mitigations"] = []

    with pytest.raises(ValidationError):
        run_security(payload)


def test_unexpected_field():
    payload = valid_payload()
    payload["unexpected"] = True

    with pytest.raises(ValidationError):
        run_security(payload)


def test_invalid_json_rejected():
    with pytest.raises(json.JSONDecodeError):
        generate_attack_scenarios(
            BRIEF,
            REQUIREMENTS,
            client=ReplayClient("invalid JSON")
        )


def test_insufficient_input_does_not_call_llm():
    class NoCallClient:
        def chat(self, *args, **kwargs):
            pytest.fail("LLM must not be called")

    result = generate_attack_scenarios(
        "hi", "", client=NoCallClient()
    )

    assert result["status"] == "insufficient_input"


def test_parser_preserves_unicode_quotes():
    payload = {
        "summary": "Use the “secure” option."
    }

    raw = json.dumps(payload, ensure_ascii=False)

    assert _extract_json(raw) == payload


def test_mock_security_output():
    result = generate_attack_scenarios(
        BRIEF, REQUIREMENTS
    )

    assert result["attack_scenarios"]
    assert result["unsafe_scenarios"]
    assert result["metadata"]["provider"] == "mock"
