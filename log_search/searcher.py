"""
Log Searcher

Main search function that combines binary search with linear scanning
to efficiently find log entries in large files.

This module provides the primary API function:
    find_first_log_after_timestamp(file_path, timestamp_str, target_message)
"""

from typing import Optional

from .parser import parse_timestamp, parse_log_line, extract_timestamp_from_line
from .binary_search import binary_search_timestamp


def find_first_log_after_timestamp(
    file_path: str,
    timestamp_str: str,
    target_message: str
) -> Optional[str]:
    """
    Find the first log line after a given timestamp that matches the target message.
    
    This function efficiently searches a large log file (too large to fit in memory)
    by combining:
    1. Binary search on byte offsets to locate the timestamp region
    2. Linear scan from that position to find the matching message
    
    Args:
        file_path: Path to the log file (UTF-8 encoded).
        timestamp_str: Timestamp in format 'YYYY-MM-DD HH:MM:SS'.
                       Search starts AFTER this timestamp.
        target_message: Full message string to search for (level + content).
                        Example: "ERROR Could not connect to database"
    
    Returns:
        The full log line as a string (including timestamp) if found, else None.
        
    Example:
        >>> find_first_log_after_timestamp(
        ...     "logs.txt",
        ...     "2023-04-10 08:00:00",
        ...     "ERROR Could not connect to database"
        ... )
        "[2023-04-10 08:01:12] ERROR Could not connect to database"
        
    Time Complexity:
        O(log n + k) where n = file size, k = lines scanned after binary search
        
    Space Complexity:
        O(1) - reads one line at a time, never loads entire file
        
    Raises:
        FileNotFoundError: If the log file doesn't exist
        ValueError: If the timestamp format is invalid
    """
    # Parse the target timestamp
    target_ts = parse_timestamp(timestamp_str)
    
    # Use binary search to find the approximate position
    # We need entries AFTER target_ts, so we search for target_ts
    # and then scan forward for timestamps > target_ts
    start_offset = binary_search_timestamp(file_path, target_ts)
    
    # Now perform linear scan from the found position
    with open(file_path, 'r', encoding='utf-8') as file:
        file.seek(start_offset)
        
        for line in file:
            line = line.rstrip('\n\r')
            
            if not line:
                continue
            
            # Parse the log line
            parsed = parse_log_line(line)
            
            if parsed is None:
                continue
            
            line_ts, message = parsed
            
            # We want entries STRICTLY AFTER the target timestamp
            if line_ts <= target_ts:
                continue
            
            # Check if the message matches
            if message == target_message:
                # Reconstruct the original line format
                return line
        
        # Reached end of file without finding a match
        return None


