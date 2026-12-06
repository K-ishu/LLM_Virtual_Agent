# Experimental Results

## Overall results

| Evaluation | Satisfied | Evaluated | Percentage |
|---|---:|---:|---:|
| Reference | 395 | 405 | 97.53% |
| Supplementary | 529 | 684 | 77.34% |

## Results by workflow

| Workflow | Reference | Supplementary |
|---|---:|---:|
| Requirements | 97.94% | 58.77% |
| Review | 100.00% | 92.11% |
| Architecture | 100.00% | 80.70% |
| Test Cases | 100.00% | 78.95% |
| Code Analysis | 100.00% | 94.74% |
| Security | 78.95% | 58.77% |

## Results by quality dimension

| Dimension | Satisfied | Evaluated | Percentage |
|---|---:|---:|---:|
| Correctness | 105 | 114 | 92.11% |
| Completeness | 98 | 114 | 85.96% |
| Relevance | 114 | 114 | 100.00% |
| Consistency | 80 | 114 | 70.18% |
| Groundedness | 90 | 114 | 78.95% |
| Practical Applicability | 42 | 114 | 36.84% |

## Interpretation

The two evaluations used different rubrics on the
same archived responses. Their scores do not represent
a comparison between different model versions.

Relevance was the strongest supplementary dimension.
Practical Applicability was the weakest.

## Software validation

The subsequent software release passed 81 of 81
automated regression tests locally.

All six workflows produced results during online
functional testing on Render.

These checks do not establish 100% LLM accuracy.

## Supporting files

- [Module scores](../results/module_scores.csv)
- [Quality dimensions](../results/global_dimension_scores.csv)
- [Module dimensions](../results/module_dimension_scores.csv)
- [Evaluation summary](../results/evaluation_summary.json)
