"""Strict validation of generated security artifacts."""

from pydantic import BaseModel, ConfigDict, Field


class StrictSchema(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
        hide_input_in_errors=True
    )


class AttackScenario(StrictSchema):
    id: str
    title: str
    asset_at_risk: str
    threat_actor: str
    scenario: str
    impact: str
    likelihood: str
    mitigations: list[str] = Field(min_length=1)
    validation_tests: list[str] = Field(min_length=1)


class UnsafeScenario(StrictSchema):
    id: str
    title: str
    scenario: str
    affected_users: list[str]
    harm: str
    mitigations: list[str] = Field(min_length=1)
    validation_tests: list[str] = Field(min_length=1)


class SecurityOutput(StrictSchema):
    threat_model_assumptions: list[str]
    attack_scenarios: list[AttackScenario] = Field(
        min_length=1
    )
    unsafe_scenarios: list[UnsafeScenario] = Field(
        min_length=1
    )
    residual_risks: list[str]


# V4.2: output contracts based on app/prompts.py.
from typing import Literal

Severity = Literal["low", "medium", "high"]


class FunctionalRequirement(StrictSchema):
    id: str
    requirement: str
    rationale: str


class NonFunctionalRequirement(FunctionalRequirement):
    quality_attribute: Literal[
        "security", "privacy", "performance", "usability", "reliability",
        "maintainability", "scalability", "other"
    ]


class RequirementsOutput(StrictSchema):
    assumptions: list[str]
    clarification_questions: list[str]
    functional_requirements: list[FunctionalRequirement] = Field(min_length=1)
    non_functional_requirements: list[NonFunctionalRequirement]
    risks: list[str]


class ReviewIssue(StrictSchema):
    id: str
    severity: Severity
    type: Literal[
        "ambiguity", "incomplete", "inconsistent", "unverifiable",
        "security", "privacy", "safety", "other"
    ]
    evidence: str
    recommendation: str


class ReviewOutput(StrictSchema):
    summary: str
    issues: list[ReviewIssue]
    improved_requirements: list[str]
    clarification_questions: list[str]


class GeneratedTestCase(StrictSchema):
    id: str
    related_requirement_ids: list[str]
    title: str
    preconditions: list[str]
    steps: list[str] = Field(min_length=1)
    expected_result: str
    priority: Severity
    test_type: Literal[
        "functional", "security", "privacy", "performance",
        "usability", "negative", "other"
    ]


class TestCasesOutput(StrictSchema):
    test_cases: list[GeneratedTestCase] = Field(min_length=1)
    coverage_notes: list[str]
    missing_information: list[str]


class ArchitectureComponent(StrictSchema):
    name: str
    responsibility: str
    inputs: list[str]
    outputs: list[str]


class ArchitectureOutput(StrictSchema):
    architecture_style: str
    components: list[ArchitectureComponent] = Field(min_length=1)
    data_flow: list[str]
    technology_stack: list[str]
    deployment_view: str
    security_privacy_considerations: list[str]
    human_in_the_loop_points: list[str]


class CodeFinding(StrictSchema):
    id: str
    severity: Severity
    category: Literal[
        "bug", "readability", "maintainability", "performance",
        "security", "privacy", "reliability", "other"
    ]
    evidence: str
    recommendation: str


class CodeAnalysisOutput(StrictSchema):
    summary: str
    assumptions: list[str]
    detected_language: str
    quality_findings: list[CodeFinding]
    refactoring_suggestions: list[str]
    safe_test_ideas: list[str]


class InsufficientInputOutput(StrictSchema):
    status: Literal["insufficient_input"]
    task: str
    message: str
    required_input: list[str]
    example_input: str
    clarification_questions: list[str] = Field(min_length=1)


def validate_generated_output(data, schema, insufficient_task):
    if data.get("status") == "insufficient_input":
        InsufficientInputOutput.model_validate(data)
        if data["task"] != insufficient_task:
            raise ValueError("Insufficient-input task mismatch")
        return
    schema.model_validate(data)
