"""
Log Generator

A utility to generate random log files for testing the log search functionality.
Can be used as both a module (imported) and a CLI script.

Usage as CLI:
    python log_generator.py --start "2023-01-01 00:00:00" \
                            --end "2023-12-31 23:59:59" \
                            --count 10000 \
                            --output logs.txt

Usage as module:
    from log_generator import generate_logs, write_logs_to_file
    
    logs = generate_logs(
        start_timestamp="2023-01-01 00:00:00",
        end_timestamp="2023-12-31 23:59:59",
        num_logs=10000
    )
    write_logs_to_file(logs, "logs.txt")
"""

import argparse
import random
from datetime import datetime, timedelta
from typing import Iterator


# Log format constants
TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"

# Available log levels with their relative weights (for realistic distribution)
LOG_LEVELS: list[tuple[str, int]] = [
    ("DEBUG", 20),
    ("INFO", 50),
    ("WARN", 15),
    ("ERROR", 10),
    ("FATAL", 5),
]

# Predefined message templates for each log level
MESSAGE_TEMPLATES: dict[str, list[str]] = {
    "DEBUG": [
        "Variable x = {}",
        "Entering function {}",
        "Exiting function {}",
        "Cache hit for key {}",
        "Cache miss for key {}",
        "Memory usage: {} MB",
        "Request processing time: {} ms",
        "Thread {} started",
        "Thread {} completed",
        "Configuration loaded from {}",
    ],
    "INFO": [
        "User {} logged in",
        "User {} logged out",
        "Request received from {}",
        "Response sent to {}",
        "File {} uploaded successfully",
        "File {} downloaded",
        "Session {} created",
        "Session {} expired",
        "Scheduled task {} started",
        "Scheduled task {} completed",
        "Service {} initialized",
        "Connection established to {}",
    ],
    "WARN": [
        "High memory usage detected: {}%",
        "Slow query detected: {} ms",
        "Deprecated API {} called",
        "Retry attempt {} for operation",
        "Rate limit approaching for {}",
        "Certificate expires in {} days",
        "Disk usage at {}%",
        "Connection pool nearly exhausted: {} remaining",
    ],
    "ERROR": [
        "Could not connect to database",
        "Failed to process request from {}",
        "File not found: {}",
        "Authentication failed for user {}",
        "Timeout waiting for {}",
        "Invalid input received: {}",
        "Service {} unavailable",
        "Database connection failed",
        "Network error: {}",
        "Permission denied for {}",
    ],
    "FATAL": [
        "System out of memory",
        "Critical database corruption detected",
        "Unrecoverable error in {}",
        "Service {} crashed",
        "Data integrity check failed",
        "Security breach detected from {}",
        "Kernel panic in module {}",
    ],
}

# Sample values to fill in message templates
SAMPLE_VALUES: list[str] = [
    "user_123", "admin", "system", "192.168.1.100", "10.0.0.1",
    "config.yaml", "data.json", "report.pdf", "main", "worker",
    "process_order", "validate_input", "send_notification",
    "cache_key_1", "session_abc", "db_pool", "api_gateway",
    "auth_service", "payment_service", "notification_service",
    "100", "200", "500", "1000", "5000", "95", "80", "3",
]


def parse_timestamp(timestamp_str: str) -> datetime:
    """
    Parse a timestamp string into a datetime object.
    
    Args:
        timestamp_str: Timestamp in format 'YYYY-MM-DD HH:MM:SS'
        
    Returns:
        datetime object
        
    Raises:
        ValueError: If the format is invalid
    """
    return datetime.strptime(timestamp_str.strip(), TIMESTAMP_FORMAT)


def format_timestamp(dt: datetime) -> str:
    """
    Format a datetime object as a timestamp string.
    
    Args:
        dt: datetime object
        
    Returns:
        Formatted timestamp string
    """
    return dt.strftime(TIMESTAMP_FORMAT)


def generate_random_timestamps(
    start: datetime,
    end: datetime,
    count: int
) -> list[datetime]:
    """
    Generate a sorted list of unique random timestamps within a range.
    
    Args:
        start: Start of the time range (inclusive)
        end: End of the time range (inclusive)
        count: Number of timestamps to generate
        
    Returns:
        Sorted list of unique datetime objects
        
    Note:
        If count exceeds the number of seconds in the range,
        this function will generate as many unique timestamps as possible.
    """
    # Calculate total seconds in range
    total_seconds = int((end - start).total_seconds())
    
    if total_seconds < 1:
        raise ValueError("End timestamp must be after start timestamp")
    
    # Ensure we don't try to generate more timestamps than possible
    actual_count = min(count, total_seconds + 1)
    
    if actual_count < count:
        print(f"Warning: Can only generate {actual_count} unique timestamps "
              f"in the given range (requested {count})")
    
    # Generate random unique offsets in seconds
    if actual_count == total_seconds + 1:
        # Need all timestamps, no need for random sampling
        offsets = list(range(total_seconds + 1))
    else:
        # Use random.sample for unique values
        offsets = sorted(random.sample(range(total_seconds + 1), actual_count))
    
    # Convert offsets to timestamps
    timestamps = [start + timedelta(seconds=offset) for offset in offsets]
    
    return timestamps


def generate_random_message(level: str) -> str:
    """
    Generate a random log message for the given level.
    
    Args:
        level: Log level (DEBUG, INFO, WARN, ERROR, FATAL)
        
    Returns:
        A random message string (without the level prefix)
    """
    templates = MESSAGE_TEMPLATES.get(level, MESSAGE_TEMPLATES["INFO"])
    template = random.choice(templates)
    
    # If template has a placeholder, fill it with a random value
    if "{}" in template:
        value = random.choice(SAMPLE_VALUES)
        return template.format(value)
    
    return template


def generate_log_line(timestamp: datetime, level: str, message: str) -> str:
    """
    Generate a formatted log line.
    
    Args:
        timestamp: Timestamp for the log entry
        level: Log level
        message: Log message content
        
    Returns:
        Formatted log line: "[YYYY-MM-DD HH:MM:SS] LEVEL  Message"
    """
    # Pad level to 5 characters for alignment
    padded_level = level.ljust(5)
    timestamp_str = format_timestamp(timestamp)
    return f"[{timestamp_str}] {padded_level} {message}"


def select_random_level() -> str:
    """
    Select a random log level based on weighted distribution.
    
    Returns:
        A log level string (DEBUG, INFO, WARN, ERROR, FATAL)
    """
    levels, weights = zip(*LOG_LEVELS)
    return random.choices(levels, weights=weights)[0]


def generate_logs(
    start_timestamp: str,
    end_timestamp: str,
    num_logs: int,
    seed: int | None = None
) -> Iterator[str]:
    """
    Generate random log entries within a timestamp range.
    
    This is a generator function that yields log lines one at a time,
    making it memory-efficient for generating large numbers of logs.
    
    Args:
        start_timestamp: Start timestamp in format 'YYYY-MM-DD HH:MM:SS'
        end_timestamp: End timestamp in format 'YYYY-MM-DD HH:MM:SS'
        num_logs: Number of log entries to generate
        seed: Optional random seed for reproducibility
        
    Yields:
        Formatted log lines as strings
        
    Example:
        >>> for log in generate_logs("2023-01-01 00:00:00", "2023-01-01 01:00:00", 10):
        ...     print(log)
    """
    if seed is not None:
        random.seed(seed)
    
    start = parse_timestamp(start_timestamp)
    end = parse_timestamp(end_timestamp)
    
    # Generate sorted unique timestamps
    timestamps = generate_random_timestamps(start, end, num_logs)
    
    # Generate a log line for each timestamp
    for ts in timestamps:
        level = select_random_level()
        message = generate_random_message(level)
        yield generate_log_line(ts, level, message)


def generate_logs_list(
    start_timestamp: str,
    end_timestamp: str,
    num_logs: int,
    seed: int | None = None
) -> list[str]:
    """
    Generate random log entries and return as a list.
    
    Same as generate_logs() but returns a complete list.
    Use generate_logs() for memory efficiency with large numbers.
    
    Args:
        start_timestamp: Start timestamp
        end_timestamp: End timestamp
        num_logs: Number of log entries
        seed: Optional random seed
        
    Returns:
        List of formatted log lines
    """
    return list(generate_logs(start_timestamp, end_timestamp, num_logs, seed))


def write_logs_to_file(
    logs: Iterator[str] | list[str],
    output_path: str,
    show_progress: bool = True
) -> int:
    """
    Write log entries to a file.
    
    Args:
        logs: Iterator or list of log lines
        output_path: Path to the output file
        show_progress: Whether to print progress (for large files)
        
    Returns:
        Number of log entries written
    """
    count = 0
    
    with open(output_path, 'w', encoding='utf-8') as file:
        for log in logs:
            file.write(log + '\n')
            count += 1
            
            # Show progress every 100,000 lines
            if show_progress and count % 100000 == 0:
                print(f"  Written {count:,} log entries...")
    
    return count


def main() -> None:
    """
    CLI entry point for the log generator.
    
    Parses command-line arguments and generates a log file.
    """
    parser = argparse.ArgumentParser(
        description="Generate random log files for testing",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --start "2023-01-01 00:00:00" --end "2023-12-31 23:59:59" --count 1000
  %(prog)s -s "2023-06-01 00:00:00" -e "2023-06-30 23:59:59" -n 10000 -o test_logs.txt
  %(prog)s --seed 42 -s "2023-01-01 00:00:00" -e "2023-01-02 00:00:00" -n 500
        """
    )
    
    parser.add_argument(
        "-s", "--start",
        required=True,
        help="Start timestamp (format: 'YYYY-MM-DD HH:MM:SS')"
    )
    parser.add_argument(
        "-e", "--end",
        required=True,
        help="End timestamp (format: 'YYYY-MM-DD HH:MM:SS')"
    )
    parser.add_argument(
        "-n", "--count",
        type=int,
        required=True,
        help="Number of log entries to generate"
    )
    parser.add_argument(
        "-o", "--output",
        default="logs.txt",
        help="Output file path (default: logs.txt)"
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Random seed for reproducible output"
    )
    parser.add_argument(
        "-q", "--quiet",
        action="store_true",
        help="Suppress progress output"
    )
    
    args = parser.parse_args()
    
    print(f"Generating {args.count:,} log entries...")
    print(f"  Time range: {args.start} to {args.end}")
    print(f"  Output file: {args.output}")
    
    if args.seed is not None:
        print(f"  Random seed: {args.seed}")
    
    try:
        logs = generate_logs(
            start_timestamp=args.start,
            end_timestamp=args.end,
            num_logs=args.count,
            seed=args.seed
        )
        
        count = write_logs_to_file(
            logs,
            args.output,
            show_progress=not args.quiet
        )
        
        print(f"\nSuccess! Generated {count:,} log entries in '{args.output}'")
        
    except ValueError as e:
        print(f"Error: {e}")
        exit(1)
    except OSError as e:
        print(f"Error writing to file: {e}")
        exit(1)


if __name__ == "__main__":
    main()
