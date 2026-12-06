import pytest
from app.assistant_core import generate_requirements


@pytest.mark.parametrize("brief", [
    "", "hi", "hello", "HI!", "hey",
    "ciao", "salam", "سلام", "test", "ok"
])
def test_generic_input_rejected(brief):
    class BlockedClient:
        def chat(self, *args, **kwargs):
            pytest.fail("Insufficient input reached the LLM")

    result = generate_requirements(
        brief, client=BlockedClient()
    )

    assert result["status"] == "insufficient_input"
    assert result["clarification_questions"]
    assert "functional_requirements" not in result
