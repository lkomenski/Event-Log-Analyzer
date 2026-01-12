"""Log generator utility for creating synthetic event log files.

This tool generates realistic test data for the Event Log Analyzer, including
normal events as well as various anomalies and data quality issues for testing
the analyzer's detection capabilities.

Usage:
    python tools/generate_logs.py
    
Outputs to: data/generated_log.csv
"""

from __future__ import annotations

import csv
import random
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import List, Tuple

# Possible event types in the log
EVENT_TYPES = ["BOOT", "CONNECT", "HEARTBEAT", "DATA_TX", "SENSOR_READ"]

# System components that can generate events
COMPONENTS = ["CORE", "COMM", "PAYLOAD", "SENSORS"]

# Valid event outcome statuses
STATUSES = ["SUCCESS", "FAIL"]

@dataclass(frozen=True)
class GenConfig:
    """Configuration parameters for log generation.
    
    Attributes:
        n_events: Total number of events to generate
        start_time: Starting timestamp for the log sequence
        avg_step_ms: Average milliseconds between events (with Gaussian noise)
        fail_rate: Probability of an event having FAIL status (0.0-1.0)
        malformed_rate: Probability of generating a malformed/invalid row (0.0-1.0)
        inject_out_of_order_rate: Probability of timestamp being out of sequence (0.0-1.0)
        inject_tx_before_connect_rate: Probability of DATA_TX before CONNECT anomaly (0.0-1.0)
        seed: Random seed for reproducible generation
    """
    n_events: int = 10000
    start_time: datetime = datetime(2026, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
    avg_step_ms: int = 250
    fail_rate: float = 0.03
    malformed_rate: float = 0.01
    inject_out_of_order_rate: float = 0.005
    inject_tx_before_connect_rate: float = 0.005
    seed: int = 42

def iso_z(dt: datetime) -> str:
    """Convert a datetime to ISO 8601 format with 'Z' suffix.
    
    Args:
        dt: Datetime object to format
    
    Returns:
        ISO 8601 formatted string with 'Z' timezone indicator (e.g., '2026-01-01T12:00:00Z')
    """
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")

def generate_events(cfg: GenConfig) -> List[Tuple[str, str, str, str]]:
    """Generate a sequence of synthetic log events with realistic patterns and anomalies.
    
    Args:
        cfg: Configuration parameters controlling event generation
    
    Returns:
        List of tuples (timestamp, event_type, component, status) representing log rows
    
    Note:
        Events are mostly sequential but include injected anomalies:
        - Out-of-order timestamps
        - Data transmissions before connection established
        - Malformed/invalid rows (missing fields, bad timestamps)
    """
    random.seed(cfg.seed)

    rows: List[Tuple[str, str, str, str]] = []
    t = cfg.start_time
    connected = False  # Track whether a successful CONNECT event has occurred

    for i in range(cfg.n_events):
        # Generate time step with Gaussian distribution for realistic variance
        step = max(1, int(random.gauss(cfg.avg_step_ms, cfg.avg_step_ms * 0.2)))
        t = t + timedelta(milliseconds=step)

        # Choose event type with weighted probabilities (biased toward HEARTBEAT/DATA_TX)
        r = random.random()
        if r < 0.10:  # 10% BOOT events
            event_type = "BOOT"
        elif r < 0.25:  # 15% CONNECT events
            event_type = "CONNECT"
        elif r < 0.55:  # 30% HEARTBEAT events
            event_type = "HEARTBEAT"
        elif r < 0.85:  # 30% DATA_TX events
            event_type = "DATA_TX"
        else:  # 15% SENSOR_READ events
            event_type = "SENSOR_READ"

        # Randomly assign component
        component = random.choice(COMPONENTS)

        # Determine success/failure based on configured failure rate
        status = "FAIL" if random.random() < cfg.fail_rate else "SUCCESS"

        # Track whether system is connected (for anomaly injection)
        if event_type == "CONNECT" and status == "SUCCESS":
            connected = True

        # Anomaly: Inject DATA_TX before CONNECT (protocol violation)
        if not connected and random.random() < cfg.inject_tx_before_connect_rate:
            event_type = "DATA_TX"

        # Anomaly: Inject out-of-order timestamp by moving backwards in time
        ts = t
        if random.random() < cfg.inject_out_of_order_rate:
            ts = ts - timedelta(seconds=random.randint(1, 3))

        # Data quality issue: Inject malformed rows with missing or invalid data
        if random.random() < cfg.malformed_rate:
            malformed_choice = random.choice(["missing_status", "bad_timestamp", "missing_component"])
            if malformed_choice == "missing_status":
                # Empty status field (should be rejected by validator)
                rows.append((iso_z(ts), event_type, component, ""))
                continue
            if malformed_choice == "bad_timestamp":
                # Unparseable timestamp string
                rows.append(("NOT_A_TIMESTAMP", event_type, component, status))
                continue
            if malformed_choice == "missing_component":
                # Empty component field
                rows.append((iso_z(ts), event_type, "", status))
                continue

        # Add valid event row
        rows.append((iso_z(ts), event_type, component, status))

    return rows

def write_csv(path: str, rows: List[Tuple[str, str, str, str]]) -> None:
    """Write event rows to a CSV file.
    
    Args:
        path: Output file path (parent directories created if needed)
        rows: List of event tuples to write
    
    Note:
        Creates the output directory structure if it doesn't exist.
        Writes CSV header: timestamp, event_type, component, status
    """
    # Ensure output directory exists
    Path(path).parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        # Write CSV header
        writer.writerow(["timestamp", "event_type", "component", "status"])
        # Write all event rows
        writer.writerows(rows)

def main() -> None:
    """Main entry point for the log generator.
    
    Generates a synthetic log file with default configuration parameters
    and saves it to data/generated_log.csv.
    """
    out_path = "data/generated_log.csv"
    
    # Use default configuration
    cfg = GenConfig()
    
    # Generate event rows
    rows = generate_events(cfg)
    
    # Write to CSV file
    write_csv(out_path, rows)
    
    print(f"Wrote {len(rows)} rows to {out_path}")

if __name__ == "__main__":
    main()
