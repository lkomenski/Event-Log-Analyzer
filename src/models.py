"""Data models for the Event Log Analyzer.

This module defines the core data structures used throughout the application
for representing log events in a type-safe, immutable way.
"""

from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Dict, Any

@dataclass(frozen=True)
class Event:
    """Represents a single event from a log file.
    
    Attributes:
        timestamp: The UTC datetime when the event occurred
        event_type: The type/category of event (e.g., 'API_CALL', 'DB_QUERY')
        component: The system component that generated the event
        status: Event outcome - either 'SUCCESS' or 'FAIL'
        details: Optional dictionary containing additional event metadata
    
    Note:
        This class is immutable (frozen=True) to prevent accidental modifications
        of log data after parsing.
    """
    timestamp: datetime
    event_type: str
    component: str
    status: str  # "SUCCESS" or "FAIL"
    details: Optional[Dict[str, Any]] = None
