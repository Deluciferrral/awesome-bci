# Web Scanner for Awesome BCI

This directory contains a web scanner tool to validate all URLs in the README.md file.

## Overview

The `scan_links.py` script extracts all URLs from README.md and checks their availability. It reports:
- ✓ Successful connections (HTTP 200)
- → Redirects (HTTP 3xx)
- ✗ Errors (HTTP 4xx/5xx, timeouts, DNS failures, etc.)

## Requirements

- Python 3.6 or higher
- Standard library only (no external dependencies)

## Usage

### Basic scan:
```bash
python3 scan_links.py
```

### With custom timeout and more workers:
```bash
python3 scan_links.py --timeout 15 --workers 20
```

### Save detailed results to JSON:
```bash
python3 scan_links.py --output scan_results.json
```

### Scan a different file:
```bash
python3 scan_links.py --readme path/to/file.md
```

## Options

- `--timeout SECONDS` - Timeout for each URL check (default: 10)
- `--workers N` - Number of concurrent workers (default: 10)
- `--output FILE` - Save detailed results to JSON file
- `--readme FILE` - Path to markdown file to scan (default: README.md)

## Output

The scanner prints:
1. Progress during scanning with status symbols
2. Summary report with counts by category
3. Detailed lists of redirects and errors

If `--output` is specified, a JSON file is created with detailed information about each URL check, including:
- URL
- Status (success/redirect/error)
- HTTP status code (if applicable)
- Final URL (for redirects)
- Error messages

## Examples

### Example output:
```
Extracting URLs from README.md...
Found 233 unique URLs

Scanning URLs...

[1/233] ✓ https://github.com/NeuroTechX/eeg-expy
[2/233] → https://example.com/old
[3/233] ✗ https://broken-link.example.com

================================================================================
SCAN REPORT
================================================================================

Total URLs scanned: 233
  ✓ Successful: 27
  → Redirects: 3
  ✗ Errors: 203
```

## Notes

- The scanner uses a custom User-Agent to avoid being blocked by websites
- Concurrent scanning with ThreadPoolExecutor for better performance
- Handles various types of errors (HTTP, DNS, timeouts, etc.)
- Exit code 0 if all URLs are successful, 1 if any errors found
