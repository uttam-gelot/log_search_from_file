"""
Log Parsing Utilities

This module provides functions to parse log entries in the format:
    [YYYY-MM-DD HH:MM:SS] LEVEL  Message Content Here

Functions:
    - parse_timestamp: Convert timestamp string to datetime object
    - parse_log_line: Parse a complete log line into components
    - extract_timestamp_from_line: Extract only the timestamp from a line
"""

from datetime import datetime
from typing import Optional


# Log format constants
TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"
TIMESTAMP_START_CHAR = "["
TIMESTAMP_END_CHAR = "]"
TIMESTAMP_LENGTH = 19  # Length of "YYYY-MM-DD HH:MM:SS"


def parse_timestamp(timestamp_str: str) -> datetime:
    """
    Parse a timestamp string into a datetime object.
    
    Args:
        timestamp_str: Timestamp in format 'YYYY-MM-DD HH:MM:SS'
        
    Returns:
        datetime object representing the timestamp
        
    Raises:
        ValueError: If the timestamp format is invalid
        
    Example:
        >>> parse_timestamp("2023-04-10 08:01:12")
        datetime.datetime(2023, 4, 10, 8, 1, 12)
    """
    return datetime.strptime(timestamp_str.strip(), TIMESTAMP_FORMAT)


def parse_log_line(line: str) -> Optional[tuple[datetime, str]]:
    """
    Parse a log line into its timestamp and message components.
    
    Args:
        line: A complete log line in format "[YYYY-MM-DD HH:MM:SS] LEVEL  Message"
    Returns:
        A tuple of (datetime, message_str) if parsing succeeds, None otherwise.
        The message_str includes the log level and message content.
    Example:
        >>> parse_log_line("[2023-04-10 08:01:12] ERROR Could not connect")
        (datetime.datetime(2023, 4, 10, 8, 1, 12), "ERROR Could not connect")
    """
    if not line or not line.startswith(TIMESTAMP_START_CHAR):
        return None
    
    try:
        # Find the closing bracket of the timestamp
        end_bracket_idx = line.find(TIMESTAMP_END_CHAR)
        if end_bracket_idx == -1:
            return None
        
        # Extract timestamp (skip the opening bracket)
        timestamp_str = line[1:end_bracket_idx]
        timestamp = parse_timestamp(timestamp_str)
        
        # Extract message (skip the bracket and space after it)
        message = line[end_bracket_idx + 1:].strip()
        
        return (timestamp, message)
    except (ValueError, IndexError):
        return None


def extract_timestamp_from_line(line: str) -> Optional[datetime]:
    """
    Extract only the timestamp from a log line.
    
    This is an optimized version that doesn't parse the full message,
    useful when we only need the timestamp for comparison.
    
    Args:
        line: A complete log line in format "[YYYY-MM-DD HH:MM:SS] LEVEL  Message"   
    Returns:
        datetime object if parsing succeeds, None otherwise
    Example:
        >>> extract_timestamp_from_line("[2023-04-10 08:01:12] ERROR msg")
        datetime.datetime(2023, 4, 10, 8, 1, 12)
    """
    if not line or len(line) < TIMESTAMP_LENGTH + 2:  # +2 for brackets
        return None
    
    if not line.startswith(TIMESTAMP_START_CHAR):
        return None
    
    try:
        # Directly extract the timestamp portion (after '[' and before ']')
        timestamp_str = line[1:TIMESTAMP_LENGTH + 1]
        return parse_timestamp(timestamp_str)
    except (ValueError, IndexError):
        return None


def format_timestamp(dt: datetime) -> str:
    """
    Format a datetime object as a timestamp string.
    
    Args:
        dt: datetime object to format   
    Returns:
        Formatted timestamp string in 'YYYY-MM-DD HH:MM:SS' format  
    Example:
        >>> format_timestamp(datetime(2023, 4, 10, 8, 1, 12))
        "2023-04-10 08:01:12"
    """
    return dt.strftime(TIMESTAMP_FORMAT)
