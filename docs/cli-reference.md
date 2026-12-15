# CLI Reference
The `aptivi` command exposes the following CLI operations.

### General

```bash
aptivi --version                # Display the installed version
aptivi init                     # Initialize configuration
aptivi doctor                   # Validate environment and configuration
aptivi doctor --check-boards    # Check public ATS employer boards
```

### Pipeline

#### Stage Selection

```bash
aptivi run                         # Execute all preparation stages
aptivi run discover enrich score   # Execute selected stages
aptivi run --dry-run               # Preview stages without execution
```

Available stages: `discover`, `enrich`, `score`, `tailor`, `cover`, `pdf`.

#### Discovery Providers

```bash
# Select a single discovery provider
aptivi run discover --source greenhouse

# Select multiple discovery providers
aptivi run discover --source greenhouse --source lever --source ashby
```

Available discovery sources: `jobspy`, `workday`, `greenhouse`,
`lever`, `ashby`, `smartextract`.

Without `--source`, the default discovery sequence is used.
Disabled ATS providers remain skipped.

The discovery summary reports new and existing records, errors,
attempts, elapsed time, and execution status (`ok`, `partial`,
`failed`, or `skipped`). A partial result indicates that some
discovery operations failed while others succeeded.

#### Execution and Concurrency

```bash
aptivi run --workers 4   # Shared worker count, subject to discovery cap
aptivi run --stream      # Execute stages concurrently

# Configure discovery and enrichment concurrency independently
aptivi run discover enrich score \
    --discovery-workers 2 \
    --enrichment-workers 4
```

#### Document Preparation

```bash
aptivi run --min-score 8         # Minimum score for tailoring and cover letters
aptivi run --validation strict   # Document validation mode
```

Supported validation modes:

- `lenient`: Skip LLM validation and ignore banned words.
- `normal`: Standard document validation (default).
- `strict`: Enforce strict document validation.


### Application Execution

```bash
aptivi apply                    # Execute eligible applications
aptivi apply --limit 10         # Limit the number of application attempts
aptivi apply --workers 3        # Set browser worker concurrency
aptivi apply --min-score 8      # Set the minimum fit score
aptivi apply --agent auto       # Automatically resolve the agent backend
aptivi apply --agent codex      # Select Codex
aptivi apply --agent claude     # Select Claude Code
aptivi apply --model MODEL      # Override the agent model
aptivi apply --dry-run          # Execute without final submission
aptivi apply --continuous       # Poll continuously for eligible vacancies
aptivi apply --headless         # Run browsers in headless mode
aptivi apply --show-log         # Enable terminal logging
aptivi apply --save-page        # Archive the final application review page
aptivi apply --url URL          # Target a specific vacancy
```

Options can be combined:

```bash
aptivi apply \
    --limit 10 \
    --workers 2 \
    --min-score 7 \
    --agent codex \
    --model MODEL \
    --save-page
```

Without `--limit`, application attempts are unlimited. Batch execution terminates when the application queue is exhausted; `--continuous` polls for newly available jobs.

Terminal logging is disabled by default. Detailed execution logs remain available under `~/.aptivi/logs/`.
Diagnostic exports, logs and review screenshots may contain personal data.
See [Security and Privacy](https://mirabelleding.github.io/Aptivi-Laboratoire/docs/SECURITY.html) before sharing these artifacts.

### Agent Learning

```bash
aptivi --agent-open-issues      # Display unresolved agent issues
aptivi --agent-resolve          # Resolve applicant knowledge gaps interactively
```

The pipeline status includes the number of unresolved agent issues.

Learning data is shared across workers and retained between execution sessions. See [Shared Agent Learning](https://mirabelleding.github.io/Aptivi-Laboratoire/docs/persistent-knowledge.html).

See [Execution and Diagnostics](https://mirabelleding.github.io/Aptivi-Laboratoire/docs/execution.html#execution-diagnostics) for logs, locks and account context.

### Application Management

```bash
aptivi apply --mark-applied URL                     # Record a manual submission
aptivi apply --mark-failed URL                      # Record a manual failure
aptivi apply --mark-failed URL --fail-reason REASON  # Record a failure with its reason
aptivi apply --reset-failed                         # Reset failed applications and attempt counts
aptivi apply --gen --url URL                        # Export a private diagnostic prompt
```

### Monitoring

```bash
aptivi status                   # Display pipeline statistics and score distributions
aptivi status --show-sources    # Include discovery source statistics
aptivi status --min-score 8     # Set the application readiness threshold
aptivi dashboard                # Open the HTML dashboard
```

The pipeline overview adapts to the résumé tailoring configuration. Tailoring and cover letter statistics are omitted when tailoring is disabled.
