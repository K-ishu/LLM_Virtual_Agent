"""Regression tests for deterministic mock classification."""

import pytest

from app.llm_client import LLMClient
from app.assistant_core import generate_test_cases


@pytest.mark.parametrize("text, expected", [
    (
        "Build a healthcare platform where patients "
        "book doctors and doctors manage schedules.",
        "clinic_booking",
    ),
    (
        "Build an application for students to manage "
        "courses, exams, deadlines and study schedules.",
        "study_planner",
    ),
    (
        "Build a platform for medical students "
        "to manage courses and study schedules.",
        "study_planner",
    ),
    (
        "Build an online store with product catalog, "
        "shopping cart, checkout and payments.",
        "generic_web_app",
    ),
    (
        "Build a platform for managing schedules "
        "and organizing daily activities.",
        "generic_web_app",
    ),
    (
        "Build a secure banking platform for loan applications.",
        "finance",
    ),
    (
        "Create a generic website with user accounts.",
        "generic_web_app",
    ),
    (
        "Build an online payment service for event tickets.",
        "generic_web_app",
    ),
    (
        "Develop a clinic system for patient appointments.",
        "clinic_booking",
    ),
])
def test_mock_domain_classification(text, expected):
    assert LLMClient._domain_from_text(text) == expected


def test_medical_workflow_generates_relevant_test(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "mock")

    requirements = (
        "Patients shall book appointments with doctors. "
        "Doctors shall manage their schedules securely."
    )

    result = generate_test_cases(
        requirements,
        use_context=False
    )

    title = result["test_cases"][0]["title"].lower()

    assert "appointment" in title
    assert "study plan" not in title
    assert result["metadata"]["provider"] == "mock"
