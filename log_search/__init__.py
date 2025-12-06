"""
Log Search Package

An efficient log file search utility using binary search on byte offsets.
Designed for searching massive log files without loading them into memory.

Main function:
    find_first_log_after_timestamp(file_path, timestamp_str, target_message)
"""

from .searcher import find_first_log_after_timestamp
from .parser import parse_log_line, parse_timestamp
from .binary_search import binary_search_timestamp

__all__ = [
    'find_first_log_after_timestamp',
    'parse_log_line',
    'parse_timestamp',
    'binary_search_timestamp',
]
