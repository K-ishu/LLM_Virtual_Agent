"""Bridge the Streamlit presentation layer to the validated assistant core."""
from app import assistant_core as core

NO_SEPARATE_REQUIREMENTS = (
    "No separate requirements artifact was provided. Use the project brief's "
    "explicit requirements only and label additional assumptions."
)


def run_structured_workflow(action, brief, client=None):
    if not isinstance(brief, str) or not brief.strip():
        raise ValueError("Project input is required")
    brief = brief.strip()
    routes = {
        "Requirements": (core.generate_requirements, (brief,)),
        "Review": (core.review_requirements, (brief,)),
        "Test Cases": (core.generate_test_cases, (brief,)),
        "Architecture": (core.suggest_architecture, (brief, NO_SEPARATE_REQUIREMENTS)),
        "Code Analysis": (core.analyze_code, (brief,)),
        "Security": (core.generate_attack_scenarios, (brief, NO_SEPARATE_REQUIREMENTS)),
    }
    if action not in routes:
        raise ValueError("Unknown workflow")
    fn, args = routes[action]
    result = fn(*args, client=client, use_context=False)
    if not isinstance(result, dict) or not result:
        raise ValueError("No structured result")
    return result


def _label(key):
    return str(key).replace("_", " ").capitalize()


def _lines(value, depth=0):
    indent = "  " * depth
    if isinstance(value, dict):
        for key, item in value.items():
            if isinstance(item, (list, dict)):
                yield indent + "- " + _label(key) + ":"
                yield from _lines(item, depth + 1)
            else:
                yield indent + "- " + _label(key) + ": " + str(item)
    elif isinstance(value, list):
        if not value:
            yield indent + "- None reported."
        for item in value:
            if isinstance(item, (dict, list)):
                yield from _lines(item, depth)
                yield ""
            else:
                yield indent + "- " + str(item)
    else:
        yield indent + str(value)


def format_workflow_result(data):
    """Use headings expected by the existing UI; retain all validated fields."""
    sections = []
    for key, value in data.items():
        sections.append("## " + _label(key) + "\n" + "\n".join(_lines(value)).strip())
    return "\n\n".join(sections)
