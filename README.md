# Efficient Log Search

A Python-based utility to efficiently search for log entries in massive log files without loading the entire file into memory. It uses **binary search on byte offsets** to locate the relevant timestamp region, ensuring high performance even with multi-gigabyte files.

## Features

*   **Memory Efficient**: Never loads the entire file into memory. Reads line-by-line or seeks to specific offsets.
*   **Fast Search**: Utilizes binary search on file byte offsets to find the starting timestamp in $O(\log n)$ time.
*   **Log Generator**: Includes a tool to generate realistic, sorted log files for testing.
*   **Zero Dependencies**: Built using only Python's standard library.

## How It Works

The solution employs a two-phase approach to efficiently locate logs:

```mermaid
flowchart TD
    Start([Start]) --> Input[/Input: File, Timestamp, Message/]
    Input --> BS[Phase 1: Binary Search]
    
    subgraph Binary Search
    BS --> Seek[Seek to Middle]
    Seek --> Align[Align to Next Line]
    Align --> Parse[Parse Timestamp]
    Parse --> Compare{Timestamp < Target?}
    Compare -- Yes --> Upper[Search Upper Half]
    Compare -- No --> Lower[Search Lower Half]
    Upper --> BS
    Lower --> BS
    end
    
    Compare -- Found Start --> Offset[Found Start Offset]
    Offset --> LS[Phase 2: Linear Scan]
    
    subgraph Linear Scan
    LS --> Read[Read Line]
    Read --> Check{Timestamp > Target\nAND\nMessage Matches?}
    Check -- No --> Read
    Check -- Yes --> Found([Return Log Line])
    Read -- EOF --> NotFound([Return None])
    end
```

## Project Structure

```
.
├── log_search/               # Core package
│   ├── __init__.py
│   ├── parser.py            # Log parsing utilities
│   ├── binary_search.py     # Binary search implementation
│   └── searcher.py          # Main search logic
├── log_generator.py          # Script to generate test logs
└── main.py                   # CLI entry point
```

## Usage

### 1. Generate Test Logs

First, create a log file to search through. You can specify the time range and number of entries.

```bash
python log_generator.py --start "2023-01-01 00:00:00" \
                        --end "2023-12-31 23:59:59" \
                        --count 100000 \
                        --output logs.txt
```

**Arguments:**
*   `--start`, `-s`: Start timestamp (YYYY-MM-DD HH:MM:SS)
*   `--end`, `-e`: End timestamp (YYYY-MM-DD HH:MM:SS)
*   `--count`, `-n`: Number of log entries to generate
*   `--output`, `-o`: Output file path (default: logs.txt)

### 2. Search Logs

Search for the first log entry that appears **after** a specific timestamp and matches the given message.

```bash
python main.py --file sample_logs.txt \
               --timestamp "2023-06-15 12:00:00" \
               --message "ERROR Could not connect to database"
```

**Arguments:**
*   `--file`, `-f`: Path to the log file
*   `--timestamp`, `-t`: Search for logs strictly after this timestamp
*   `--message`, `-m`: The exact message content (including level) to find

### Example Output

```text
Found:
[2023-06-15 14:23:10] ERROR Could not connect to database
```

If no match is found, the script will exit with a "Not found" message.

