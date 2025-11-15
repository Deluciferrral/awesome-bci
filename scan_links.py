#!/usr/bin/env python3
"""
Web Scanner for Awesome BCI Repository

This script scans all URLs in README.md and checks their availability.
It reports broken links, redirects, and successful connections.

Usage:
    python scan_links.py [--timeout SECONDS] [--output FILE]
"""

import re
import sys
import argparse
import urllib.request
import urllib.error
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from collections import defaultdict
import json


class LinkScanner:
    def __init__(self, timeout=10, max_workers=10):
        self.timeout = timeout
        self.max_workers = max_workers
        self.results = defaultdict(list)
        
    def extract_urls_from_markdown(self, filepath):
        """Extract all URLs from a markdown file."""
        urls = set()
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Match markdown links: [text](url)
        markdown_links = re.findall(r'\[([^\]]+)\]\(([^\)]+)\)', content)
        for text, url in markdown_links:
            if url.startswith('http://') or url.startswith('https://'):
                urls.add(url)
        
        # Match bare URLs
        bare_urls = re.findall(r'(?:^|\s)(https?://[^\s\)]+)', content)
        urls.update(bare_urls)
        
        return sorted(urls)
    
    def check_url(self, url):
        """Check if a URL is accessible."""
        try:
            # Create a request with a user agent to avoid being blocked
            req = urllib.request.Request(
                url,
                headers={
                    'User-Agent': 'Mozilla/5.0 (compatible; Link-Checker/1.0; +https://github.com/Deluciferrral/awesome-bci)'
                }
            )
            
            with urllib.request.urlopen(req, timeout=self.timeout) as response:
                status_code = response.getcode()
                final_url = response.geturl()
                
                if final_url != url:
                    return {
                        'url': url,
                        'status': 'redirect',
                        'status_code': status_code,
                        'final_url': final_url,
                        'error': None
                    }
                else:
                    return {
                        'url': url,
                        'status': 'success',
                        'status_code': status_code,
                        'final_url': final_url,
                        'error': None
                    }
                    
        except urllib.error.HTTPError as e:
            return {
                'url': url,
                'status': 'http_error',
                'status_code': e.code,
                'final_url': None,
                'error': str(e)
            }
        except urllib.error.URLError as e:
            return {
                'url': url,
                'status': 'url_error',
                'status_code': None,
                'final_url': None,
                'error': str(e)
            }
        except Exception as e:
            return {
                'url': url,
                'status': 'error',
                'status_code': None,
                'final_url': None,
                'error': str(e)
            }
    
    def scan_urls(self, urls):
        """Scan multiple URLs concurrently."""
        results = []
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_url = {executor.submit(self.check_url, url): url for url in urls}
            
            # Process completed tasks
            for i, future in enumerate(as_completed(future_to_url), 1):
                result = future.result()
                results.append(result)
                
                # Print progress
                status_symbol = {
                    'success': '✓',
                    'redirect': '→',
                    'http_error': '✗',
                    'url_error': '✗',
                    'error': '✗'
                }
                symbol = status_symbol.get(result['status'], '?')
                print(f"[{i}/{len(urls)}] {symbol} {result['url'][:80]}", flush=True)
        
        return results
    
    def categorize_results(self, results):
        """Categorize results by status."""
        categorized = defaultdict(list)
        for result in results:
            categorized[result['status']].append(result)
        return categorized
    
    def print_report(self, categorized):
        """Print a summary report."""
        print("\n" + "="*80)
        print("SCAN REPORT")
        print("="*80)
        
        total = sum(len(urls) for urls in categorized.values())
        success_count = len(categorized['success'])
        redirect_count = len(categorized['redirect'])
        error_count = len(categorized['http_error']) + len(categorized['url_error']) + len(categorized['error'])
        
        print(f"\nTotal URLs scanned: {total}")
        print(f"  ✓ Successful: {success_count}")
        print(f"  → Redirects: {redirect_count}")
        print(f"  ✗ Errors: {error_count}")
        
        if categorized['redirect']:
            print(f"\n{'='*80}")
            print(f"REDIRECTS ({len(categorized['redirect'])})")
            print(f"{'='*80}")
            for result in categorized['redirect']:
                print(f"\n{result['url']}")
                print(f"  → {result['final_url']}")
        
        if categorized['http_error']:
            print(f"\n{'='*80}")
            print(f"HTTP ERRORS ({len(categorized['http_error'])})")
            print(f"{'='*80}")
            for result in categorized['http_error']:
                print(f"\n{result['url']}")
                print(f"  Status: {result['status_code']} - {result['error']}")
        
        if categorized['url_error']:
            print(f"\n{'='*80}")
            print(f"URL ERRORS ({len(categorized['url_error'])})")
            print(f"{'='*80}")
            for result in categorized['url_error']:
                print(f"\n{result['url']}")
                print(f"  Error: {result['error']}")
        
        if categorized['error']:
            print(f"\n{'='*80}")
            print(f"OTHER ERRORS ({len(categorized['error'])})")
            print(f"{'='*80}")
            for result in categorized['error']:
                print(f"\n{result['url']}")
                print(f"  Error: {result['error']}")
    
    def save_json_report(self, results, filepath):
        """Save results to a JSON file."""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2)
        print(f"\nDetailed results saved to: {filepath}")


def main():
    parser = argparse.ArgumentParser(
        description='Scan URLs in README.md for availability'
    )
    parser.add_argument(
        '--timeout',
        type=int,
        default=10,
        help='Timeout for each URL check in seconds (default: 10)'
    )
    parser.add_argument(
        '--workers',
        type=int,
        default=10,
        help='Number of concurrent workers (default: 10)'
    )
    parser.add_argument(
        '--output',
        type=str,
        help='Output JSON file for detailed results'
    )
    parser.add_argument(
        '--readme',
        type=str,
        default='README.md',
        help='Path to README.md file (default: README.md)'
    )
    
    args = parser.parse_args()
    
    # Create scanner
    scanner = LinkScanner(timeout=args.timeout, max_workers=args.workers)
    
    # Extract URLs
    print(f"Extracting URLs from {args.readme}...")
    try:
        urls = scanner.extract_urls_from_markdown(args.readme)
    except FileNotFoundError:
        print(f"Error: {args.readme} not found!")
        return 1
    
    print(f"Found {len(urls)} unique URLs\n")
    
    if not urls:
        print("No URLs found in the file.")
        return 0
    
    # Scan URLs
    print("Scanning URLs...\n")
    results = scanner.scan_urls(urls)
    
    # Categorize and print report
    categorized = scanner.categorize_results(results)
    scanner.print_report(categorized)
    
    # Save JSON report if requested
    if args.output:
        scanner.save_json_report(results, args.output)
    
    # Return exit code based on errors
    error_count = len(categorized['http_error']) + len(categorized['url_error']) + len(categorized['error'])
    return 1 if error_count > 0 else 0


if __name__ == '__main__':
    sys.exit(main())
