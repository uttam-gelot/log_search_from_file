"""
Binary Search on Byte Offsets

This module implements binary search on a log file's byte positions to efficiently
locate entries by timestamp without loading the entire file into memory.

The key insight is that since log entries are sorted by timestamp, we can:
1. Seek to a byte offset in the middle of the file
2. Align to the next complete line boundary
3. Read and parse the timestamp
4. Adjust our search range based on comparison

This achieves O(log n) seeks where n is the file size in bytes.
"""

import os
from datetime import datetime
from typing import BinaryIO, Optional

from .parser import extract_timestamp_from_line


def _read_line_at_offset(file: BinaryIO, offset: int) -> tuple[int, Optional[str]]:
    """
    Seek to the given offset and read the next complete line.
    
    When we seek to an arbitrary byte offset, we might land in the middle of a line.
    This function handles this by:
    1. If offset > 0, reading until we find a newline (discarding partial line)
    2. Then reading the next complete line
    
    Args:
        file: Open file handle in binary mode
        offset: Byte offset to start from
        
    Returns:
        A tuple of (line_start_offset, line_text) where:
        - line_start_offset is the byte offset where the line begins
        - line_text is the decoded line content (or None if EOF)
        
    Note:
        The file position will be advanced past the returned line.
    """
    file.seek(offset)
    
    # If we're not at the start, we might be in the middle of a line
    # Read and discard until we hit a newline
    if offset > 0:
        file.readline()  # Discard partial line
    
    # Record the position where the complete line starts
    line_start = file.tell()
    
    # Read the complete line
    line_bytes = file.readline()
    
    if not line_bytes:
        return (line_start, None)
    
    try:
        line_text = line_bytes.decode('utf-8').rstrip('\n\r')
        return (line_start, line_text)
    except UnicodeDecodeError:
        return (line_start, None)


def binary_search_timestamp(file_path: str, target_ts: datetime) -> int:
    """
    Find the byte offset where log entries have timestamps >= target_ts.
    
    Uses binary search on byte offsets to efficiently locate the position
    in a sorted log file where timestamps transition from < target_ts to >= target_ts.
    
    Args:
        file_path: Path to the log file (UTF-8 encoded)
        target_ts: Target timestamp to search for
        
    Returns:
        Byte offset (0-indexed) to start reading from. This is the position
        of the first line with timestamp >= target_ts, or the end of file
        if no such line exists.
        
    Algorithm:
        Standard binary search adapted for byte offsets:
        - low = 0, high = file_size
        - At each step, check the timestamp at mid offset
        - Adjust range based on comparison
        
    Time Complexity: O(log n) where n is file size in bytes
    Space Complexity: O(1)
    """
    file_size = os.path.getsize(file_path)
    
    if file_size == 0:
        return 0
    
    with open(file_path, 'rb') as file:
        low = 0
        high = file_size
        result_offset = file_size  # Default to end of file if not found
        
        while low < high:
            mid = (low + high) // 2
            
            # Read the line at mid offset
            line_offset, line_text = _read_line_at_offset(file, mid)
            
            if line_text is None:
                # We've gone past the last line, search in lower half
                high = mid
                continue
            
            # Extract timestamp from the line
            line_ts = extract_timestamp_from_line(line_text)
            
            if line_ts is None:
                # Couldn't parse timestamp, try moving forward
                # This shouldn't happen with well-formed logs
                high = mid
                continue
            
            if line_ts < target_ts:
                # This line is before our target, search in upper half
                # Move past this line
                low = file.tell()
            else:
                # This line is at or after our target
                # Record this as a potential result and search in lower half
                result_offset = line_offset
                high = mid
        
        # Final check: verify the result offset contains a valid line
        if result_offset < file_size:
            file.seek(result_offset)
            line = file.readline()
            if line:
                return result_offset
        
        return result_offset


def find_first_line_at_or_after(file_path: str, target_ts: datetime) -> Optional[int]:
    """
    Find the byte offset of the first log line with timestamp >= target_ts.
    
    This is a convenience wrapper around binary_search_timestamp that
    validates the result.
    
    Args:
        file_path: Path to the log file
        target_ts: Target timestamp
        
    Returns:
        Byte offset of the first matching line, or None if no such line exists
    """
    file_size = os.path.getsize(file_path)
    
    if file_size == 0:
        return None
    
    offset = binary_search_timestamp(file_path, target_ts)
    
    if offset >= file_size:
        return None
    
    return offset
