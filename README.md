# LLM-Powered Virtual Assistant for Software Engineering

An academic project for the **AI Systems Engineering** course at the University of Naples Federico II. The system assists early-stage software engineering by transforming natural-language project briefs or supplied source code into structured, reviewable engineering artifacts.

## Project Overview

The assistant follows a human-in-the-loop approach: users provide input, select one of six specialized workflows, inspect the generated artifact, revise the input and rerun when necessary, and export the result. The human remains responsible for final engineering decisions.

The prototype combines a Streamlit interface, an OpenAI-compatible LLM client, task-specific prompts, structured output validation, local authentication and project-brief history, experimental evaluation, automated software tests, Docker packaging, GitHub Actions, and a live Render deployment. Kubernetes manifests support optional orchestration.

## Live Links

- **GitHub repository:** https://github.com/K-ishu/LLM_Virtual_Agent
- **Live application:** https://llm-virtual-agent-1.onrender.com

## Main Features

- Local account registration, login and logout, with password hashing, duplicate username checks and optional email.
- User-specific project-brief history.
- Six software-engineering workflows and a separate general AI chat.
- Task-specific prompts, JSON parsing and Pydantic schema validation.
- Requirements input guard for specified generic inputs (e.g., `hi`); insufficient input and workflow failures are distinguished from successful results.
- Verified export formats: Markdown, Word and PDF. JSON is used internally; JSON download was not reverified in the final acceptance checks.
- Optional local retrieval context; disabled in the main experiment and current structured UI workflow.
- Mock provider mode for automated tests, fixed evaluation inputs and archived model responses.
- Docker, GitHub Actions, Render cloud deployment and Kubernetes manifests.

## Workflow Modules

| Module | Purpose |
|---|---|
| Requirements | Generate assumptions, clarification questions, functional and non-functional requirements, and risks. |
| Review | Identify ambiguity, missing acceptance criteria, contradictions and improvement opportunities. |
| Test Cases | Generate structured test cases with IDs, preconditions, steps, expected results and priority; link requirement IDs when available. |
| Architecture | Propose architecture style, components, data flows and technical considerations. |
| Code Analysis | Analyze supplied source code, identify quality findings and suggest improvements; state limitations when only a description is provided. |
| Security | Identify defensive threat scenarios, risks, mitigations and proposed validation tests. |

Generated test cases and security checks are recommendations, not evidence that the target application has been executed or tested.

## System Architecture

```mermaid
flowchart TD
    UI[Streamlit UI] --> Adapter[Workflow adapter]
    Adapter --> Core[Assistant core: six tasks]
    Core --> Guard{Known generic Requirements input?}
    Guard -->|Yes| Clarify[Insufficient input / clarification]
    Guard -->|No| Prompts[Task-specific prompts]
    Prompts --> Client[LLM client: OpenAI-compatible or mock]
    Client --> Schema[JSON parsing and Pydantic validation]
    Schema --> Results[Structured results or explicit error]
    Results --> UI
    Clarify --> UI
    UI <--> History[Local user-specific brief history]
    UI --> Chat[General AI chat: text mode]
    Chat --> TextClient[LLM client: text response]
    TextClient --> UI
    Context[Optional local context / disabled in main experiment] -.-> Core
```

This is a simplified logical view. General chat uses a separate text-mode response path and does not require the structured workflow schemas. The input guard is limited to specified generic Requirements inputs; it is not a universal semantic validator. Evaluation and deployment pipelines are separate from request execution.

| Component | Responsibility |
|---|---|
| `app/streamlit_app.py` | Interface, workflow selection, history, output display and export. |
| `app/workflow_adapter.py` | Routes structured UI workflows through the assistant core and formats results. |
| `app/assistant_core.py` | Six task functions and Requirements input guard. |
| `app/prompts.py` | Task-specific instructions. |
| `app/llm_client.py` | OpenAI-compatible provider, mock mode and text-mode chat. |
| `app/output_schemas.py` | Structured output schemas and validation. |
| `evaluation/` | Evaluation scripts and existing evaluation artifacts. |
| `tests/` | Automated software regression tests. |

## Project Structure

```text
LLM_Virtual_Agent/
├── app/
│   ├── streamlit_app.py
│   ├── workflow_adapter.py
│   ├── assistant_core.py
│   ├── llm_client.py
│   ├── prompts.py
│   └── output_schemas.py
├── data/
├── data_sources/
├── evaluation/
│   └── evaluate_with_rubric.py
├── tests/
├── .github/workflows/
├── k8s/
├── Dockerfile
├── docker-compose.yml
├── render.yaml
├── requirements.txt
└── README.md
```

Selected paths only; this is not an exhaustive directory listing.

## Functional Requirements

The identifiers below follow the detailed academic report's consolidated numbering. They describe intended behavior, not exhaustive acceptance-test coverage.

| ID | Requirement |
|---|---|
| FR1 | Allow account creation, login and logout using local credentials. |
| FR2 | Support username registration, password confirmation, duplicate username checks and optional email. |
| FR3 | Accept a project brief or source-code text. |
| FR4 | Allow selection of one of six workflow modules. |
| FR5 | Generate structured requirements and clarification questions. |
| FR6 | Review requirements for ambiguity, contradictions and missing criteria. |
| FR7 | Generate structured test cases and link requirement IDs when available. |
| FR8 | Suggest system architecture and technical considerations. |
| FR9 | Analyze supplied code and identify quality issues and improvement opportunities. |
| FR10 | Generate defensive threat scenarios, mitigations and validation tests. |
| FR11 | Maintain user-specific project-brief history. |
| FR12 | Export results in verified documentation formats: PDF, Word and Markdown. |
| FR13 | Support optional local retrieval context. |
| FR14 | Provide a separate general AI chat. |
| FR15 | Return `insufficient_input` for specified generic Requirements inputs before invoking the LLM. |
| FR16 | Validate structured outputs and distinguish failure, insufficient input and successful completion. |

## Non-Functional Requirements

| ID | Quality attribute | Design requirement / evidence boundary |
|---|---|---|
| NFR1 | Usability | Simple web interface; no formal usability study. |
| NFR2 | Responsiveness | Suitable for academic demonstration; no measured latency SLA. |
| NFR3 | Reliability | Repeated execution and explicit error states; selected behavior covered by tests. |
| NFR4 | Reproducibility | Fixed inputs, prompts, mock mode and archived responses. |
| NFR5 | Security | Password hashing and secret handling; no comprehensive penetration test. |
| NFR6 | Privacy | User-scoped history; external model processing remains a consideration. |
| NFR7 | Maintainability | Separate UI, adapter, core, client, prompts and schemas. |
| NFR8 | Portability | Local and container/cloud execution; Kubernetes configuration. |
| NFR9 | Scalability readiness | Replicas and resource configuration; no load benchmark. |
| NFR10 | Observability | Health endpoint and deployment logs. |
| NFR11 | Exportability | Downloadable documentation artifacts. |
| NFR12 | Deployment readiness | Docker, GitHub Actions, Render and Kubernetes manifests. |

## Data Strategy and Reproducibility

The project includes local data-preparation and optional retrieval capabilities. The main scientific evaluation uses a fixed benchmark of 20 project briefs, not live web crawling or retrieval-augmented generation. Public examples and local corpus preparation are distinct from the fixed evaluation dataset.

The real-provider generation phase requires network access. Archived outputs allow the existing judgments and aggregate scores to be inspected and recomputed without generating new responses. Mock-mode testing is separate from real-provider quality evaluation. Fixed prompts do not guarantee identical outputs from a live LLM.

## Experimental Evaluation

### Experimental design

| Parameter | Value |
|---|---|
| Evaluated system | Archived V3 experiment (before final integration improvements) |
| Model | `openai/gpt-oss-120b` via an OpenAI-compatible provider |
| Project briefs | 20 |
| Workflow modules | 6 |
| Archived responses | 120 (20 × 6) |
| Pilot | 6 responses (PB-002); excluded from main results |
| Main evaluation | 114 responses (19 per module) |
| Local retrieval (RAG) | Disabled |
| Scoring | Binary criterion judgments (satisfied / not satisfied) |

Two rubrics are applied to the same 114 archived main responses:

1. **Reference evaluation:** task-specific predefined checks, with a variable number of checks per module. The main analysis contains 405 criteria.
2. **Supplementary evaluation:** AI-assisted post-hoc scoring across six quality dimensions, one binary judgment per response and dimension (114 × 6 = 684 judgments). This is exploratory and was not independently expert-validated.

The criteria satisfaction rate is `satisfied / evaluated × 100`. It is not the fraction of completely correct responses or a general model accuracy score. The pilot reference result is 16/18 (88.89%) and is reported separately.

### Main evaluation results

| Evaluation | Satisfied | Evaluated | Not satisfied | Criteria satisfaction rate |
|---|---:|---:|---:|---:|
| Reference | 395 | 405 | 10 | **97.53%** |
| Supplementary | 529 | 684 | 155 | **77.34%** |

The difference of **20.19 percentage points** reflects different rubrics on the same archived responses. It is not a measured improvement or degradation between system versions.

### Results by workflow

| Workflow | Main responses | Reference | Reference rate | Supplementary | Supplementary rate |
|---|---:|---:|---:|---:|---:|
| Requirements | 19 | 95/97 | 97.94% | 67/114 | 58.77% |
| Review | 19 | 38/38 | 100.00% | 105/114 | 92.11% |
| Test Cases | 19 | 97/97 | 100.00% | 90/114 | 78.95% |
| Architecture | 19 | 97/97 | 100.00% | 92/114 | 80.70% |
| Code Analysis | 19 | 38/38 | 100.00% | 108/114 | 94.74% |
| Security | 19 | 30/38 | 78.95% | 67/114 | 58.77% |
| **Total** | **114** | **395/405** | **97.53%** | **529/684** | **77.34%** |

### Supplementary results by quality dimension

| Dimension | Satisfied responses | Rate |
|---|---:|---:|
| Correctness | 105/114 | 92.11% |
| Completeness | 98/114 | 85.96% |
| Relevance | 114/114 | 100.00% |
| Consistency | 80/114 | 70.18% |
| Groundedness | 90/114 | 78.95% |
| Practical Applicability | 42/114 | 36.84% |

The supplementary evaluation indicates high relevance and correctness but limited practical applicability. Code Analysis and Review have the highest supplementary module rates; Requirements and Security have the lowest. Dimension-specific scoring rules vary by workflow, so aggregated values are descriptive. No controlled comparison against other LLMs or RAG configurations was performed.

### Evaluation evidence and integrity

- All 120 archived response hashes were checked against the recorded manifest.
- Consolidation aggregated existing judgments without new external API requests.
- A subsequent integrity check reported 5 output files and 129 source files verified, with no files modified.
- Local consolidated records include `consolidated_summary.json`, `module_scores.csv`, `module_dimension_scores.csv`, `global_dimension_scores.csv`, `consolidated_supplementary_audit.csv` and `output_hashes.json`.
- These records were generated in the local evaluation archive. Their publication in this repository is not established by this README update. Older repository evaluation files may contain earlier figures; the tables above report the consolidated archived experiment.

Hash checks establish agreement with recorded hashes, not the semantic correctness of judgments or independent scientific validation. The consolidated results are specific to the archived V3 experiment, not measurements of the final deployed release.

## Software Validation and Final Release

The later integration introduced structured output schemas, task-specific prompt handling, a workflow adapter, explicit error states, general chat in text mode, and a targeted Requirements input guard. For example, the input `hi` previously produced invented greeting-application requirements; the final guard returns `insufficient_input` and requests more information.

| Validation | Observed result |
|---|---|
| Local automated regression suite | **81/81 passed** (mock provider; includes 10 input-guard cases) |
| Pull request CI #37 | Passed |
| Main branch CI #38 | Passed |
| Docker build and publish #35 | Passed |
| Render deployment | Succeeded / Live, commit `5e7c11d`, 6 December 2026 |
| Online workflow smoke checks | **6/6 workflows produced results** |
| Online generic input guard | Insufficient-input warning observed |
| Online source-code analysis, chat and exports | Final checks confirmed by the project author |

These are software and functional acceptance checks, not a second experimental LLM benchmark. The final deployed release has not been re-evaluated with the complete archived benchmark protocol. Successful schema validation does not guarantee semantic accuracy.

## Local Execution

### Linux / WSL

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app/streamlit_app.py --browser.gatherUsageStats false
```

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app/streamlit_app.py --browser.gatherUsageStats false
```

Open http://localhost:8501. Configure the provider through the project's environment settings for real-model execution; do not commit API keys. For mock execution, set `LLM_PROVIDER=mock` in the environment.

### Automated tests (Linux / WSL)

```bash
env -u PYTHONPATH PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
  LLM_PROVIDER=mock OPENAI_API_KEY="" \
  python -m pytest tests/ -o addopts="" -q
```

This command avoids loading unrelated external pytest plugins (including ROS plugins in the development environment) and runs the isolated mock-provider suite.

## Docker Execution

```bash
docker build -t llm-se-assistant:local .
docker run --rm -p 8501:8501 -e LLM_PROVIDER=mock llm-se-assistant:local
```

Open http://localhost:8501. Mock mode is intended for demonstration and testing, not as evidence of real-model performance.

## Render Deployment

The application was manually deployed on Render from merge commit `5e7c11d` on 6 December 2026. Render reported successful deployment in 23.7 seconds. The existing public URL remains unchanged:

https://llm-virtual-agent-1.onrender.com

The free instance may spin down after inactivity. Local prototype runtime data may not persist across redeployments or restarts; durable production storage and concurrency guarantees have not been established.

## Kubernetes Deployment

The project includes Kubernetes manifests for namespace, ConfigMap, Secret template, Deployment, Service, Ingress, replicas, health probes, resource requests/limits and security context.

The following commands describe the existing Kubernetes deployment procedure; ensure the correct cluster context, image and environment configuration before applying manifests:

```bash
kubectl config current-context
kubectl apply -f k8s/
kubectl -n llm-se-assistant rollout status deployment/llm-se-assistant
kubectl -n llm-se-assistant get pods --show-labels
kubectl -n llm-se-assistant get svc
kubectl -n llm-se-assistant get endpoints
kubectl -n llm-se-assistant port-forward svc/llm-se-assistant 8501:80
```

**Historical validation:** an earlier local Docker Desktop Kubernetes deployment reported two running replicas, a ClusterIP service on port 80, two pod endpoints on port 8501 and a successful rollout. The final merged release has not been independently revalidated on Kubernetes. This is orchestration-readiness evidence, not proof of managed cloud Kubernetes deployment or measured scalability.

## CI/CD

The release workflow followed these steps:

1. Local development and automated regression tests.
2. GitHub pull request and CI checks.
3. Merge to `main` (PR #1; merge commit `5e7c11d`).
4. Docker image build and GHCR publishing through GitHub Actions.
5. Main-branch CI verification.
6. Manual Render deployment and online functional verification.

Main-branch CI and Docker publishing are separate workflows; the diagram describes the release process, not a guaranteed dependency gate between the jobs. Render deployment was manually triggered for this release. No claim of fully automatic production deployment is made.

[GitHub Actions](https://github.com/K-ishu/LLM_Virtual_Agent/actions) · [Pull request #1](https://github.com/K-ishu/LLM_Virtual_Agent/pull/1)

## Security and Privacy

The earlier project implementation documents password hashing, local authentication, logout/session handling, duplicate username checks and user-scoped history. Deployment configuration includes a Secret template and container security settings such as no privilege escalation and dropped capabilities. These are prototype design controls, not evidence of comprehensive security certification or penetration testing.

The Security workflow provides defensive suggestions and proposed validation tests. It does not execute those tests against a target system. Users should avoid submitting secrets or sensitive personal data to the external LLM provider. Future hardening includes durable storage, stronger authorization, password reset, email verification, MFA, rate limiting, secret management and monitoring.

## Limitations and Future Work

| Limitation | Future work |
|---|---|
| Single model and fixed benchmark | Controlled multi-model evaluation and expanded benchmark coverage. |
| AI-assisted post-hoc scoring without independent experts | Blinded expert review and inter-rater agreement. |
| Practical applicability: 36.84% | More actionable outputs, explicit assumptions and traceable acceptance criteria. |
| RAG disabled in main experiment | Matched RAG-on/RAG-off experiment. |
| Final release not re-benchmarked | Separately archived final-release scientific evaluation. |
| Limited generic-input guard and semantic guarantees | Stronger semantic validation and robust clarification handling. |
| Prototype persistence and authorization | Durable database and production-oriented access controls. |
| Code analysis limited to supplied input | Repository-level static analysis and controlled execution-based validation. |
| No load benchmark or final Kubernetes verification | Load testing, cluster validation and observability. |
| Minor UI contrast and PDF Unicode issues | Accessibility and export rendering improvements. |

## Academic Contribution and Conclusion

The project demonstrates the feasibility of an end-to-end LLM-based software-engineering assistant with six specialized workflows, human review, structured output validation, automated software tests and real cloud deployment. The scientific evaluation shows strong reference-check coverage and relevance, but the supplementary rubric reveals substantial limitations in practical applicability and other quality dimensions.

The system is a working academic prototype rather than a production-certified SaaS platform. Its contribution is the integration of software-engineering workflows, systematic evaluation, human oversight and deployment evidence, with limitations stated explicitly.

## Evaluation Documentation and Results

- [Evaluation Methodology](docs/evaluation_methodology.md)
- [Experimental Results](docs/experimental_results.md)
- [Limitations and Future Work](docs/limitations.md)
- [Evaluation Summary](results/evaluation_summary.json)
- [Module Scores](results/module_scores.csv)
- [Global Quality Dimensions](results/global_dimension_scores.csv)
- [Module-Level Quality Dimensions](results/module_dimension_scores.csv)

The final evaluation results are reported in the files above.
Earlier evaluation artifacts are retained for historical reference.
