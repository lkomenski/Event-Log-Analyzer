"""Main entry point for the Event Log Analyzer application.

This script orchestrates the complete analysis workflow:
1. Ingest and parse CSV log files
2. Analyze events for patterns and anomalies
3. Format and display the analysis report

Usage:
    python main.py [path_to_log.csv]
    
If no file path is provided, defaults to 'data/sample_log.csv'.
"""

from __future__ import annotations
import sys

from ingest_csv import ingest_csv
from analyze import analyze, format_report

def main() -> int:
    """Main application entry point.
    
    Returns:
        Exit code (0 for success)
    
    Note:
        Accepts an optional command-line argument for the CSV file path.
        If not provided, uses the default sample log file.
    """
    # Get file path from command line or use default
    file_path = sys.argv[1] if len(sys.argv) > 1 else "data/sample_log.csv"

    # Ingest CSV and parse events
    events, stats = ingest_csv(file_path)
    
    # Analyze events and generate report
    report = analyze(events)
    
    # Display formatted results
    print(format_report(file_path, stats, report))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
