"""Analysis module for extracting insights from event logs.

This module provides functions to analyze collections of events and generate
reports about event distributions, failures, and anomalies.
"""

from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
from collections import deque


from models import Event

@dataclass(frozen=True)
class AnalysisReport:
    """Results of analyzing a collection of events.
    
    Attributes:
        events_by_type: Count of events grouped by event_type
        failures_by_component: Count of failed events grouped by component
        out_of_order_timestamps: Number of events with timestamps earlier than previous event
        data_tx_before_connect: Number of DATA_TX events before any successful CONNECT
        failure_bursts: Number of failure bursts (5+ failures within 10 seconds)
    """
    events_by_type: Dict[str, int]
    failures_by_component: Dict[str, int]
    out_of_order_timestamps: int
    data_tx_before_connect: int
    failure_bursts: int

def analyze(events: List[Event], sort_by_time: bool = False) -> AnalysisReport:
    """Analyze a list of events and generate summary statistics.
    
    Args:
        events: List of Event objects to analyze
        sort_by_time: If True, sort events by timestamp before analysis
    
    Returns:
        AnalysisReport containing event distributions, failure counts, and anomalies including:
        - Event type distribution
        - Failures by component
        - Out-of-order timestamp detection
        - Data transmissions before connection
        - Failure burst detection (5+ failures within 10-second windows)
    
    Note:
        Events are analyzed in the order they appear unless sort_by_time=True.
        Failure bursts use a sliding 10-second window with a threshold of 5 failures.
    """
    connected = False
    tx_before_connect = 0
    events_by_type: Dict[str, int] = {}
    failures_by_component: Dict[str, int] = {}
    
    # Failure burst detection: sliding window of FAIL event timestamps
    fail_window = deque()  # Stores timestamps of recent FAIL events
    window = timedelta(seconds=10)  # Time window for burst detection
    threshold = 5  # Minimum failures to count as a burst
    failure_bursts = 0

    out_of_order = 0
    prev_ts: datetime | None = None

    # Optionally sort events by timestamp for chronological analysis
    if sort_by_time:
        events = sorted(events, key=lambda e: e.timestamp)

    for e in events:
        # Count events by type
        events_by_type[e.event_type] = events_by_type.get(e.event_type, 0) + 1
        
        # Track failures by component and detect failure bursts
        if e.status == "FAIL":
            failures_by_component[e.component] = failures_by_component.get(e.component, 0) + 1
            
            # Add failure timestamp to sliding window
            fail_window.append(e.timestamp)

            # Remove failures outside the 10-second window
            while fail_window and (e.timestamp - fail_window[0]) > window:
                fail_window.popleft()
            
            # Detect burst: when exactly 5 failures exist in the window
            # (counting only once per burst by checking exact threshold)
            if len(fail_window) == threshold:
                failure_bursts += 1

        # Detect out-of-order timestamps (potential data quality issue)
        if prev_ts is not None and e.timestamp < prev_ts:
            out_of_order += 1
        prev_ts = e.timestamp

        # Track data transmissions before connection established
        if e.event_type == "CONNECT" and e.status == "SUCCESS":
            connected = True
        if not connected and e.event_type == "DATA_TX":
            tx_before_connect += 1

    return AnalysisReport(
        events_by_type=events_by_type,
        failures_by_component=failures_by_component,
        out_of_order_timestamps=out_of_order,
        data_tx_before_connect=tx_before_connect,
        failure_bursts=failure_bursts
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

    # Event distribution by type (sorted by count, descending)
    lines.append("Events by type:")
    for k, v in sorted(report.events_by_type.items(), key=lambda kv: kv[1], reverse=True):
        lines.append(f"  {k}: {v}")
    lines.append("")

    # Failure analysis by component (sorted by count, descending)
    lines.append("Failures by component:")
    if report.failures_by_component:
        for k, v in sorted(report.failures_by_component.items(), key=lambda kv: kv[1], reverse=True):
            lines.append(f"  {k}: {v}")
    else:
        lines.append("  (none)")
    lines.append("")

    # Anomaly detection results: data quality issues and operational problems
    lines.append("Anomalies:")
    lines.append(f"  Out-of-order timestamps: {report.out_of_order_timestamps}")
    lines.append(f"  DATA_TX before CONNECT: {report.data_tx_before_connect}")
    lines.append(f"  Failure bursts (>= 5 FAILs in 10s): {report.failure_bursts}")
    return "\n".join(lines)
