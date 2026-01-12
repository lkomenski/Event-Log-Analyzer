"""Main entry point for the Event Log Analyzer application.

This script orchestrates the complete analysis workflow:
1. Parse command-line arguments for file path and options
2. Ingest and parse CSV log files into structured events
3. Analyze events for patterns, failures, and anomalies
4. Format and display the comprehensive analysis report

Usage:
    python main.py [file] [--sort-by-time]
    
Arguments:
    file: Path to CSV log file (default: data/sample_log.csv)
    --sort-by-time: Sort events by timestamp before analysis
    
Examples:
    python main.py data/sample_log.csv
    python main.py data/generated_log.csv --sort-by-time
"""

from __future__ import annotations

import argparse
from ingest_csv import ingest_csv
from analyze import analyze, format_report

def main() -> int:
    """Main application entry point with argument parsing.
    
    Returns:
        Exit code (0 for success)
    
    Note:
        Supports optional sorting of events by timestamp before analysis.
        This can help identify temporal patterns and correct out-of-order data.
    """
    # Configure command-line argument parser
    parser = argparse.ArgumentParser(description="Analyze event logs and detect anomalies.")
    parser.add_argument(
        "file", 
        nargs="?", 
        default="data/sample_log.csv", 
        help="Path to a CSV log file"
    )
    parser.add_argument(
        "--sort-by-time", 
        action="store_true", 
        help="Sort events by timestamp before analysis"
    )

    # Parse command-line arguments
    args = parser.parse_args()

    # Ingest CSV and parse events into structured objects
    events, stats = ingest_csv(args.file)
    
    # Analyze events with optional time-based sorting
    report = analyze(events, sort_by_time=args.sort_by_time)
    
    # Display formatted analysis results
    print(format_report(args.file, stats, report))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
