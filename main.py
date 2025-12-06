#!/usr/bin/env python3
"""
Log Search CLI

Command-line interface for searching log files efficiently.

Usage:
    python main.py --file logs.txt \
                   --timestamp "2023-04-10 08:00:00" \
                   --message "ERROR Could not connect to database"
"""

import argparse
import sys
import time
from typing import Optional

from log_search import find_first_log_after_timestamp


def search_log(
    file_path: str,
    timestamp: str,
    message: str,
    verbose: bool = False
) -> Optional[str]:
    """
    Search for a log entry and optionally print timing info.
    
    Args:
        file_path: Path to the log file
        timestamp: Target timestamp
        message: Target message to find
        verbose: Whether to print timing information
        
    Returns:
        The matching log line if found, None otherwise
    """
    if verbose:
        print(f"Searching in: {file_path}")
        print(f"After timestamp: {timestamp}")
        print(f"For message: {message}")
        print()
    
    start_time = time.perf_counter()
    
    result = find_first_log_after_timestamp(file_path, timestamp, message)
    
    end_time = time.perf_counter()
    elapsed_ms = (end_time - start_time) * 1000
    
    if verbose:
        print(f"Search completed in {elapsed_ms:.2f} ms")
        print()
    
    return result


def main() -> None:
    """
    CLI entry point for the log searcher.
    """
    parser = argparse.ArgumentParser(
        description="Efficiently search large log files by timestamp and message",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s -f logs.txt -t "2023-04-10 08:00:00" -m "ERROR Could not connect to database"
  %(prog)s --file large_logs.txt --timestamp "2023-06-15 12:00:00" --message "INFO User admin logged in"
        """
    )
    
    parser.add_argument(
        "-f", "--file",
        required=True,
        help="Path to the log file"
    )
    parser.add_argument(
        "-t", "--timestamp",
        required=True,
        help="Search for logs AFTER this timestamp (format: 'YYYY-MM-DD HH:MM:SS')"
    )
    parser.add_argument(
        "-m", "--message",
        required=True,
        help="Full message to search for (e.g., 'ERROR Could not connect to database')"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Print detailed output including timing"
    )
    
    args = parser.parse_args()
    
    try:
        result = search_log(
            args.file,
            args.timestamp,
            args.message,
            args.verbose
        )
        
        if result:
            print("Found:")
            print(result)
        else:
            print("Not found: No matching log entry after the specified timestamp")
            sys.exit(1)
            
    except FileNotFoundError:
        print(f"Error: File not found: {args.file}")
        sys.exit(2)
    except ValueError as e:
        print(f"Error: Invalid timestamp format: {e}")
        sys.exit(3)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(4)


if __name__ == "__main__":
    main()
