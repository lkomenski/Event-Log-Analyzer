"""CSV ingestion module for reading and parsing event log files.

This module provides functionality to read CSV files containing event logs,
validate the data, and convert rows into structured Event objects.
"""

from __future__ import annotations
import csv
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import List, Tuple

from models import Event

# Valid status values for event outcomes
VALID_STATUSES = {"SUCCESS", "FAIL"}

@dataclass(frozen=True)
class IngestStats:
    """Statistics from a CSV ingestion operation.
    
    Attributes:
        total_rows: Total number of data rows processed (excludes header)
        valid_events: Number of successfully parsed Event objects
        invalid_rows: Number of rows that failed validation or parsing
    """
    total_rows: int
    valid_events: int
    invalid_rows: int

def _parse_timestamp(ts: str) -> datetime:
    """Parse an ISO 8601 timestamp string into a UTC datetime object.
    
    Args:
        ts: Timestamp string in ISO format (e.g., '2026-01-01T12:00:00Z')
    
    Returns:
        datetime object normalized to UTC timezone
    
    Note:
        Converts 'Z' suffix to '+00:00' for Python's fromisoformat() compatibility.
    """
    if ts.endswith("Z"):
        ts = ts[:-1] + "+00:00"
    return datetime.fromisoformat(ts).astimezone(timezone.utc)

def ingest_csv(path: str) -> Tuple[List[Event], IngestStats]:
    """Read and parse a CSV log file into Event objects.
    
    Args:
        path: File path to the CSV file to ingest
    
    Returns:
        Tuple containing:
            - List of successfully parsed Event objects
            - IngestStats with processing statistics
    
    Raises:
        ValueError: If the CSV is missing required columns
        FileNotFoundError: If the specified file doesn't exist
    
    Note:
        Invalid rows are silently skipped and counted in stats.invalid_rows.
        This allows processing to continue even with some malformed data.
    """
    events: List[Event] = []
    total_rows = 0
    invalid_rows = 0

    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        required_cols = {"timestamp", "event_type", "component", "status"}

        # Validate that CSV has all required columns before processing
        if reader.fieldnames is None or not required_cols.issubset(set(reader.fieldnames)):
            raise ValueError(f"CSV is missing required columns: {sorted(required_cols)}")

        # Process each row, skipping invalid entries
        for row in reader:
            total_rows += 1
            try:
                # Extract and clean field values
                ts_raw = (row.get("timestamp") or "").strip()
                event_type = (row.get("event_type") or "").strip()
                component = (row.get("component") or "").strip()
                status = (row.get("status") or "").strip().upper()

                # Validate all required fields are present and status is valid
                if not ts_raw or not event_type or not component or status not in VALID_STATUSES:
                    raise ValueError("Missing field(s) or invalid status")

                # Parse timestamp into datetime object
                ts = _parse_timestamp(ts_raw)

                # Create Event object and add to results
                events.append(Event(
                    timestamp=ts,
                    event_type=event_type,
                    component=component,
                    status=status,
                    details=None
                ))
            except Exception:
                # Count invalid rows but continue processing
                invalid_rows += 1

    # Build statistics summary
    stats = IngestStats(
        total_rows=total_rows,
        valid_events=len(events),
        invalid_rows=invalid_rows
    )
    return events, stats
