#!/usr/bin/env python3
"""DNS resolution CLI tool with support for multiple record types."""

import argparse
import sys
import socket
import dns.resolver
import json
from typing import List, Dict, Any


def resolve_dns(hostname: str, record_type: str = 'A', nameserver: str = None) -> List[Dict[str, Any]]:
    """Resolve DNS records for a hostname."""
    resolver = dns.resolver.Resolver()
    
    if nameserver:
        resolver.nameservers = [nameserver]
    
    results = []
    try:
        answers = resolver.resolve(hostname, record_type)
        for rdata in answers:
            results.append({
                'hostname': hostname,
                'type': record_type,
                'value': str(rdata),
                'ttl': answers.ttl
            })
    except dns.resolver.NXDOMAIN:
        results.append({'hostname': hostname, 'error': 'Domain does not exist'})
    except dns.resolver.NoAnswer:
        results.append({'hostname': hostname, 'error': f'No {record_type} records found'})
    except dns.resolver.Timeout:
        results.append({'hostname': hostname, 'error': 'DNS query timeout'})
    except Exception as e:
        results.append({'hostname': hostname, 'error': str(e)})
    
    return results


def format_output(results: List[Dict[str, Any]], output_format: str) -> str:
    """Format results based on output format."""
    if output_format == 'json':
        return json.dumps(results, indent=2)
    else:
        lines = []
        for result in results:
            if 'error' in result:
                lines.append(f"{result['hostname']}: ERROR - {result['error']}")
            else:
                lines.append(f"{result['hostname']} ({result['type']}) TTL={result['ttl']}: {result['value']}")
        return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description='DNS resolution CLI tool')
    parser.add_argument('hostname', nargs='+', help='Hostname(s) to resolve')
    parser.add_argument('-t', '--type', default='A', 
                        choices=['A', 'AAAA', 'CNAME', 'MX', 'NS', 'TXT', 'SOA', 'PTR'],
                        help='DNS record type (default: A)')
    parser.add_argument('-n', '--nameserver', help='Custom nameserver to use')
    parser.add_argument('-f', '--format', choices=['text', 'json'], default='text',
                        help='Output format (default: text)')
    
    args = parser.parse_args()
    
    all_results = []
    for hostname in args.hostname:
        results = resolve_dns(hostname, args.type, args.nameserver)
        all_results.extend(results)
    
    output = format_output(all_results, args.format)
    print(output)
    
    # Exit with error code if any lookup failed
    if any('error' in r for r in all_results):
        sys.exit(1)


if __name__ == '__main__':
    main()
