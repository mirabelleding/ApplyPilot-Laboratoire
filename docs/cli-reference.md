# CLI Reference
Both `applypilot` and `pilot` invoke the same CLI. Commands and options
are interchangeable.

### General

```bash
applypilot --version                # Display the installed version
applypilot init                     # Initialize configuration
applypilot doctor                   # Validate environment and configuration
applypilot doctor --check-boards    # Check public ATS employer boards
```

### Pipeline

#### Stage Selection

```bash
applypilot run                         # Execute all preparation stages
applypilot run discover enrich score   # Execute selected stages
applypilot run --dry-run               # Preview stages without execution
```

Available stages: `discover`, `enrich`, `score`, `tailor`, `cover`, `pdf`.

#### Discovery Providers

```bash
# Select a single discovery provider
applypilot run discover --source greenhouse

# Select multiple discovery providers
applypilot run discover --source greenhouse --source lever --source ashby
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
applypilot run --workers 4   # Shared worker count, subject to discovery cap
applypilot run --stream      # Execute stages concurrently

# Configure discovery and enrichment concurrency independently
applypilot run discover enrich score \
    --discovery-workers 2 \
    --enrichment-workers 4
```

#### Document Preparation

```bash
applypilot run --min-score 8         # Minimum score for tailoring and cover letters
applypilot run --validation strict   # Document validation mode
```

Supported validation modes:

- `lenient`: Skip LLM validation and ignore banned words.
- `normal`: Standard document validation (default).
- `strict`: Enforce strict document validation.


### Application Execution

```bash
applypilot apply                    # Execute eligible applications
applypilot apply --limit 10         # Limit the number of application attempts
applypilot apply --workers 3        # Set browser worker concurrency
applypilot apply --min-score 8      # Set the minimum fit score
applypilot apply --agent auto       # Automatically resolve the agent backend
applypilot apply --agent codex      # Select Codex
applypilot apply --agent claude     # Select Claude Code
applypilot apply --model MODEL      # Override the agent model
applypilot apply --dry-run          # Execute without final submission
applypilot apply --continuous       # Poll continuously for eligible vacancies
applypilot apply --headless         # Run browsers in headless mode
applypilot apply --show-log         # Enable terminal logging
applypilot apply --save-page        # Archive the final application review page
applypilot apply --url URL          # Target a specific vacancy
```

Options can be combined:

```bash
applypilot apply \
    --limit 10 \
    --workers 2 \
    --min-score 7 \
    --agent codex \
    --model MODEL \
    --save-page
```

Without `--limit`, application attempts are unlimited. Batch execution terminates when the application queue is exhausted; `--continuous` polls for newly available jobs.

Terminal logging is disabled by default. Detailed execution logs remain available under `~/.applypilot/logs/`.
Diagnostic exports, logs and review screenshots may contain personal data.
See [Security and Privacy](SECURITY.md) before sharing these artefacts.

### Agent Learning

```bash
applypilot --agent-open-issues      # Display unresolved agent issues
applypilot --agent-resolve          # Resolve applicant knowledge gaps interactively
```

The pipeline status includes the number of unresolved agent issues.

Learning data is shared across workers and retained between execution sessions. See [Shared Agent Learning](persistent-knowledge.md).

See [Execution and Diagnostics](execution.md#execution-diagnostics) for logs, locks and account context.

### Application Management

```bash
applypilot apply --mark-applied URL                     # Record a manual submission
applypilot apply --mark-failed URL                      # Record a manual failure
applypilot apply --mark-failed URL --fail-reason REASON  # Record a failure with its reason
applypilot apply --reset-failed                         # Reset failed applications and attempt counts
applypilot apply --gen --url URL                        # Export a private diagnostic prompt
```

### Monitoring

```bash
applypilot status                   # Display pipeline statistics and score distributions
applypilot status --show-sources    # Include discovery source statistics
applypilot status --min-score 8     # Set the application readiness threshold
applypilot dashboard                # Open the HTML dashboard
```

The pipeline overview adapts to the résumé tailoring configuration. Tailoring and cover letter statistics are omitted when tailoring is disabled.
