"""Permanent contract tests for the five additional output schemas."""
import copy
import json
from types import SimpleNamespace

import pytest
from pydantic import ValidationError
from app import assistant_core as core

BRIEF = "Build a banking portal for users to submit and track loan applications securely."
REQ = "FR-1: The system shall allow customers to submit loan applications securely."
CODE = "def average(values):\n    return sum(values) / len(values)"
CASES = [
    (core.generate_requirements, (BRIEF,), "functional_requirements", "requirements_generation"),
    (core.review_requirements, (REQ,), "issues", "requirements_review"),
    (core.generate_test_cases, (REQ,), "test_cases", "test_case_generation"),
    (core.suggest_architecture, (BRIEF, REQ), "components", "architecture_suggestion"),
    (core.analyze_code, (CODE,), "quality_findings", "code_analysis"),
]


class ReplayClient:
    def __init__(self, data):
        self.data = data

    def chat(self, *args, **kwargs):
        return SimpleNamespace(text=json.dumps(self.data), provider="replay", model="test-model")


@pytest.fixture(params=CASES, ids=[c[0].__name__ for c in CASES])
def case(request, monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "mock")
    fn, args, field, task = request.param
    data = fn(*args)
    assert data["metadata"]["provider"] == "mock"
    data.pop("metadata")
    return fn, args, field, task, data


def test_valid_output(case):
    fn, args, field, task, data = case
    result = fn(*args, client=ReplayClient(data))
    assert result[field] == data[field]
    assert result["metadata"]["provider"] == "replay"


def test_missing_field(case):
    fn, args, field, task, data = case
    del data[field]
    with pytest.raises(ValidationError):
        fn(*args, client=ReplayClient(data))


def test_wrong_type(case):
    fn, args, field, task, data = case
    data[field] = "not a list"
    with pytest.raises(ValidationError):
        fn(*args, client=ReplayClient(data))


def test_unexpected_field(case):
    fn, args, field, task, data = case
    data["unexpected"] = True
    with pytest.raises(ValidationError):
        fn(*args, client=ReplayClient(data))


def test_insufficient_input_contract(case):
    fn, args, field, task, data = case
    payload = json.loads(core.LLMClient._insufficient_input_response(task))
    result = fn(*args, client=ReplayClient(payload))
    assert result["status"] == "insufficient_input"
    del payload["clarification_questions"]
    with pytest.raises(ValidationError):
        fn(*args, client=ReplayClient(payload))


@pytest.mark.parametrize("fn,args,field,key", [
    (core.generate_requirements, (BRIEF,), "non_functional_requirements", "quality_attribute"),
    (core.review_requirements, (REQ,), "issues", "severity"),
    (core.generate_test_cases, (REQ,), "test_cases", "test_type"),
    (core.analyze_code, (CODE,), "quality_findings", "category"),
])
def test_invalid_enum(fn, args, field, key, monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "mock")
    data = fn(*args)
    data.pop("metadata")
    data[field][0][key] = "invalid_enum_value"
    with pytest.raises(ValidationError):
        fn(*args, client=ReplayClient(data))
