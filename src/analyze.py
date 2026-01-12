"""Analysis module for extracting insights from event logs.

This module provides functions to analyze collections of events and generate
reports about event distributions, failures, and anomalies.
"""

from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, List, Tuple

from models import Event

@dataclass(frozen=True)
class AnalysisReport:
    """Results of analyzing a collection of events.
    
    Attributes:
        events_by_type: Count of events grouped by event_type
        failures_by_component: Count of failed events grouped by component
        out_of_order_timestamps: Number of events with timestamps earlier than previous event
    """
    events_by_type: Dict[str, int]
    failures_by_component: Dict[str, int]
    out_of_order_timestamps: int

def analyze(events: List[Event]) -> AnalysisReport:
    """Analyze a list of events and generate summary statistics.
    
    Args:
        events: List of Event objects to analyze
    
    Returns:
        AnalysisReport containing event distributions, failure counts, and anomalies
    
    Note:
        Events are assumed to be in the order they appear in the source file.
        Out-of-order detection compares each event's timestamp with the previous one.
    """
    events_by_type: Dict[str, int] = {}
    failures_by_component: Dict[str, int] = {}

    out_of_order = 0
    prev_ts: datetime | None = None

    for e in events:
        # Count events by type
        events_by_type[e.event_type] = events_by_type.get(e.event_type, 0) + 1
        
        # Track failures by component
        if e.status == "FAIL":
            failures_by_component[e.component] = failures_by_component.get(e.component, 0) + 1

        # Detect out-of-order timestamps (potential data quality issue)
        if prev_ts is not None and e.timestamp < prev_ts:
            out_of_order += 1
        prev_ts = e.timestamp

    return AnalysisReport(
        events_by_type=events_by_type,
        failures_by_component=failures_by_component,
        out_of_order_timestamps=out_of_order
    )

def format_report(file_path: str, ingest_stats, report: AnalysisReport) -> str:
    """Format an analysis report as a human-readable string.
    
    Args:
        file_path: Path to the analyzed file (for display purposes)
        ingest_stats: Statistics from the CSV ingestion process
        report: Analysis results to format
    
    Returns:
        Multi-line string containing formatted report with sections for:
        - File info and ingestion statistics
        - Event type distribution
        - Failure counts by component
        - Detected anomalies
    """
    lines: List[str] = []
    
    # File and ingestion summary
    lines.append(f"File: {file_path}")
    lines.append(f"Total rows: {ingest_stats.total_rows}")
    lines.append(f"Valid events: {ingest_stats.valid_events}")
    lines.append(f"Invalid rows: {ingest_stats.invalid_rows}")
    lines.append("")

    # Event distribution by type
    lines.append("Events by type:")
    for k in sorted(report.events_by_type.keys()):
        lines.append(f"  {k}: {report.events_by_type[k]}")
    lines.append("")

    # Failure analysis by component
    lines.append("Failures by component:")
    if report.failures_by_component:
        for k in sorted(report.failures_by_component.keys()):
            lines.append(f"  {k}: {report.failures_by_component[k]}")
    else:
        lines.append("  (none)")
    lines.append("")

    # Anomaly detection results
    lines.append("Anomalies:")
    lines.append(f"  Out-of-order timestamps: {report.out_of_order_timestamps}")

    return "\n".join(lines)
