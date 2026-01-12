# Event Log Analyzer (Python)

A command-line tool for analyzing timestamped event logs. This analyzer validates raw log data, summarizes system behavior, and detects anomalies useful for debugging, observability, and correctness verification in event-driven systems.

The project emphasizes correctness, linear scalability, and clear reasoning over UI or visualization.

---

## Overview

Modern software systems emit large volumes of timestamped event logs that must be interpreted correctly under time pressure. This tool is designed to help engineers quickly understand system behavior, identify failures, and surface subtle sequencing issues from raw event streams.

The analyzer processes events in a single pass, producing human-readable summaries and anomaly indicators that support debugging, testing, and operational analysis.

---

## Features

### Ingestion & Validation

- Parses CSV log files using a strict schema
- Performs row-level validation and skips malformed entries
- Tracks total rows, valid events, and invalid rows
- Enforces required fields and ISO-8601 timestamp format

### Summary Metrics

- Counts events grouped by `event_type`
- Counts failed events grouped by `component`
- Outputs summaries sorted by highest frequency for readability

### Anomaly Detection

- **Out-of-order timestamps**  
  Detects events whose timestamps regress relative to their order in the source file, indicating potential ingestion or data-quality issues.

- **DATA_TX before CONNECT**  
  Flags data transmission events that occur before a successful connection is established, indicating possible sequencing or state-management errors.

- **Failure bursts**  
  Detects bursts defined as **five or more `FAIL` events occurring within a 10-second sliding window**, useful for identifying transient instability or cascading failures.

---

## Input Format

The analyzer expects CSV files with the following headers:

```csv
timestamp,event_type,component,status
```

Example row:

```csv
2026-01-01T12:00:02Z,DATA_TX,COMM,FAIL
```

### Field Constraints

- `timestamp` must be ISO-8601 formatted
- `status` must be either `SUCCESS` or `FAIL`
- All fields are required

Malformed rows are skipped, counted, and reported without halting analysis.

---

## Usage

Analyze a log file:

```bash
python src/main.py data/sample_log.csv
python src/main.py data/generated_log.csv
```

Optionally sort events by timestamp before analysis:

```bash
python src/main.py data/generated_log.csv --sort-by-time
```

**IMPORTANT:** Sorting events by timestamp disables meaningful detection of out-of-order timestamps, which rely on source order.

---

## Log Generation

This project includes a synthetic log generator to support large-scale testing and validation of anomaly detection logic.

```bash
python tools/generate_logs.py
```

The generator produces realistic event streams with:

- Weighted event distributions (e.g., HEARTBEAT and DATA_TX occurring more frequently)
- Configurable failure rates
- Injected malformed rows (missing fields, invalid timestamps)
- Injected out-of-order timestamps
- Controlled failure bursts
- Deterministic output via seeded randomness

This allows the analyzer to be tested repeatably under known conditions and makes anomaly counts interpretable and reproducible.

---

## Implementation Notes

- All aggregation and analysis is O(n) over the event stream
- Failure burst detection uses a sliding window implemented with a deque, providing amortized O(1) updates per event
- Events are analyzed in source order unless explicitly sorted via CLI
- Analysis logic is decoupled from ingestion, allowing additional data sources to be added without refactoring
- The internal `Event` model provides a stable abstraction boundary between ingestion and analysis

---

## Design Intent

This tool is intentionally minimal and focused. It is designed to:

- Make system behavior observable from raw logs
- Surface subtle correctness and sequencing issues
- Scale linearly with input size
- Remain readable, auditable, and easy to reason about
- Reflect real-world engineering tradeoffs rather than academic exercises

The absence of UI and external dependencies is deliberate.

---

## Future Extensions

- Ingest additional sources (JSON logs, public APIs) normalized into the same internal `Event` model
- Emit structured output (e.g., JSON reports) for integration with other tooling
- Add per-component failure burst analysis
- Support configurable anomaly thresholds via CLI arguments
- Introduce severity scoring for detected anomalies