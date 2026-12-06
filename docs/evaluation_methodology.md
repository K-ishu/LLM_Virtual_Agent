# Evaluation Methodology

## Experimental design

- 20 fixed software engineering project briefs.
- Six specialized AI workflows.
- 120 archived LLM responses.
- Six pilot responses excluded from the main evaluation.
- 114 main responses, with 19 per workflow.
- Retrieval-augmented generation disabled.

## Reference evaluation

Task-specific rubric criteria were assessed across the
114 main responses.

## Supplementary evaluation

The same archived responses were assessed using six
binary quality dimensions:

1. Correctness
2. Completeness
3. Relevance
4. Consistency
5. Groundedness
6. Practical Applicability

The supplementary evaluation contains 684 judgments.

The reported percentages represent satisfied criteria
divided by evaluated criteria, not general model accuracy.

The supplementary assessment was AI-assisted and was
not independently validated by human experts.

## Reproducibility

Archived responses and SHA-256 verification preserve
the evaluated response set. Supplementary scoring
did not require new external LLM API requests.

Software regression tests and production smoke tests
are reported separately from the V3 model evaluation.
