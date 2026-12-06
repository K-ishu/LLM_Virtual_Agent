import ast
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace

import pytest
from app import workflow_adapter as adapter
from app.llm_client import LLMClient


@pytest.mark.parametrize("action,name,count", [
    ("Requirements", "generate_requirements", 1),
    ("Review", "review_requirements", 1),
    ("Test Cases", "generate_test_cases", 1),
    ("Architecture", "suggest_architecture", 2),
    ("Code Analysis", "analyze_code", 1),
    ("Security", "generate_attack_scenarios", 2),
])
def test_workflow_routes_to_core(monkeypatch, action, name, count):
    calls = []
    def fake(*args, **kwargs):
        calls.append((args, kwargs))
        return {"summary": "validated result"}
    monkeypatch.setattr(adapter.core, name, fake)
    client = object()
    result = adapter.run_structured_workflow(action, "sample input", client=client)
    assert result == {"summary": "validated result"}
    assert len(calls) == 1
    assert len(calls[0][0]) == count
    assert calls[0][0][0] == "sample input"
    assert calls[0][1] == {"client": client, "use_context": False}
    if count == 2:
        assert calls[0][0][1] == adapter.NO_SEPARATE_REQUIREMENTS


def test_format_preserves_nested_values():
    data = {"attack_scenarios": [{"id": "AS-1", "mitigations": ["Control A"],
                                 "validation_tests": ["Test A"]}],
            "residual_risks": ["Risk A"], "metadata": {"provider": "mock"}}
    text = adapter.format_workflow_result(data)
    for part in ("## Attack scenarios", "AS-1", "Control A", "Test A", "Risk A", "mock"):
        assert part in text


def test_insufficient_input_not_converted_to_success(monkeypatch):
    result = {"status": "insufficient_input", "clarification_questions": ["Who uses it?"]}
    monkeypatch.setattr(adapter.core, "generate_requirements", lambda *a, **k: result)
    assert adapter.run_structured_workflow("Requirements", "hi") == result


def test_core_error_propagates(monkeypatch):
    def fail(*a, **k):
        raise ValueError("invalid schema")
    monkeypatch.setattr(adapter.core, "generate_requirements", fail)
    with pytest.raises(ValueError, match="invalid schema"):
        adapter.run_structured_workflow("Requirements", "test input")


def test_provider_text_and_json_modes(monkeypatch):
    import openai
    calls = []
    def create(**kwargs):
        calls.append(kwargs)
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="result"))])
    fake = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    monkeypatch.setattr(openai, "OpenAI", lambda **kw: fake)
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "test-not-a-real-key")
    client = LLMClient()
    client.chat("structured", "input")
    client.chat_text("plain text", "input")
    assert calls[0]["response_format"] == {"type": "json_object"}
    assert "response_format" not in calls[1]


class State(dict):
    __getattr__ = dict.__getitem__
    __setattr__ = dict.__setitem__


@pytest.mark.parametrize("status,expected", [("completed", "success"),
    ("insufficient_input", "warning"), ("failure", "error"), ("empty", "warning")])
def test_actual_ui_button_branch(status, expected):
    # Exercise the actual button control block without starting Streamlit.
    source = Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py"
    tree = ast.parse(source.read_text(encoding="utf-8"))
    nodes = [n for n in ast.walk(tree) if isinstance(n, ast.If)
             and isinstance(n.test, ast.Name) and n.test.id == "run_clicked"]
    assert len(nodes) == 1
    events = []
    state = State(project_brief="Example input", workflow_result="old result")
    st = SimpleNamespace(session_state=state, spinner=lambda *_: nullcontext(),
        success=lambda msg: events.append("success"), warning=lambda msg: events.append("warning"),
        error=lambda msg: events.append("error"))
    def run(action, brief):
        if status == "failure":
            raise RuntimeError("provider failure")
        state.workflow_result = "" if status == "empty" else "new result"
        return status
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(source), "exec"),
         {"st": st, "run_clicked": True, "action": "Requirements", "run_workflow": run})
    assert events == [expected]
    if status in {"failure", "empty"}:
        assert state.workflow_result == ""
