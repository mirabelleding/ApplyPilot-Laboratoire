# Preparation Pipeline and Application Execution

Aptivi separates vacancy discovery and application preparation from autonomous application execution. The preparation pipeline consists of modular stages that can be executed sequentially, concurrently, or individually.

| Stage | Description |
|---|---|
| Discover | Multi-source vacancy discovery, canonical deduplication, and availability tracking |
| Enrich | Extraction and consolidation of job descriptions |
| Score | LLM-based evaluation of candidate–position compatibility |
| Tailor | Position-specific résumé adaptation |
| Cover | Generation of targeted cover letters |
| PDF | Conversion of application documents to PDF |
| Apply | Autonomous browser-driven application execution |

Stages can be executed independently or combined into an integrated workflow. Résumé tailoring, cover letter generation, and automated submission are optional, allowing the pipeline to accommodate different application strategies.

### 1. Discover

Discovers vacancies across multiple sources:

- Job boards through JobSpy
- Workday employer portals
- Greenhouse, Lever, and Ashby public APIs
- Direct career sites through SmartExtract

Discovery incorporates canonical vacancy identification, cross-source deduplication, posting freshness assessment, provider-level concurrency controls, and employer board health monitoring.

Original discovery records are retained, while recognized duplicate vacancies share a canonical processing queue for subsequent pipeline stages.

*Unknown posting dates are retained. Failed board requests do not mark vacancies closed. Remote eligibility is inferred from available posting metadata and must still be verified before applying.*

### 2. Enrich

Retrieves complete job descriptions from discovered vacancies through a layered extraction strategy:

1. JSON-LD structured data
2. CSS selector-based extraction
3. LLM-assisted extraction for unrecognized page structures

Enriched descriptions provide the contextual information required for compatibility assessment and application document preparation.

### 3. Score

Evaluates vacancies against the applicant's résumé, professional experience, skills, and configured preferences using the selected LLM provider.

The model evaluates candidate suitability (1–10) and position desirability (0–10) independently. The aggregate fit score is computed programmatically as the weighted sum of these two values. Weights are configured in `searches.yaml` and must sum to one. A nonzero desirability weight requires candidate preferences.

The minimum score threshold determines eligibility for subsequent processing. Failed LLM invocations remain retryable rather than being interpreted as low-fit evaluations.

### 4. Tailor

Generates a position-specific résumé by reorganizing existing experience, emphasizing relevant qualifications, and incorporating appropriate terminology from the job description.

Applicant-defined `resume_facts` and skill boundaries constrain the tailoring process, preserving factual accuracy without introducing unsupported qualifications or experience.

The quality of generated résumés depends on the capabilities of the configured LLM. Factual constraints and validation mitigate unsupported modifications but do not guarantee the quality, relevance or presentation of generated content.

When résumé tailoring is disabled, the original résumé is retained for application submission.

### 5. Cover

Generates a targeted cover letter based on the job description, applicant profile, and relevant professional experience.

Cover letters are prepared in advance and made available to application agents where required.

### 6. PDF

Converts prepared résumés and cover letters into PDF documents for
application submission.

Document conversion is executed independently of the application agent,
allowing prepared materials to be reused across execution attempts.

### 7. Apply

Executes applications through the configured Claude Code or Codex agent, using Playwright MCP for browser interaction.

Application execution encompasses:

- Form navigation and completion
- Document uploads and screening question responses
- Recruitment account registration and session management
- Optional Simplify Copilot and Gmail integrations
- Application submission and outcome classification
- Structured agent reflection and persistent learning

Parallel workers share applicant knowledge, operational lessons, and recruitment account observations across execution sessions.

Application progress, outcomes, and token consumption are displayed through a live terminal dashboard, with persistent measurements retained for historical analysis.

Applications requiring additional information, explicit authorization, or human participation are classified for subsequent review.

See [CLI Reference](https://mirabelleding.github.io/Aptivi-Laboratoire/docs/cli-reference.html) for stage selection and execution options.
