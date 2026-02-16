"""
CLI Interface - Command-line interface for recon tool.

Provides modular, flag-based interface for running recon modules independently.
"""

import argparse
import logging
import sys
from pathlib import Path

from modules import (
    WhoisModule,
    DNSModule,
    SubdomainModule,
    PortScanner,
    ReportGenerator,
)


# Configure logging
def setup_logging(verbose: bool = False) -> None:
    """
    Setup logging configuration.

    Args:
        verbose: Enable debug logging
    """
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    )


def run_all_modules(
    target: str,
    verbose: bool = False,
    output_dir: str = './reports',
) -> None:
    """
    Run all recon modules on target.

    Args:
        target: Target domain
        verbose: Enable verbose output
        output_dir: Directory for reports
    """
    print(f"\n[*] Starting comprehensive reconnaissance on {target}")
    print("[*] This may take a few minutes...\n")

    report = ReportGenerator(target, output_dir)

    # WHOIS Lookup
    print("[*] Running WHOIS lookup...")
    whois = WhoisModule(target, verbose=verbose)
    whois_output = whois.lookup()
    print(whois_output)
    report.add_module_data('WHOIS', whois_output)

    # DNS Enumeration
    print("[*] Running DNS enumeration...")
    dns = DNSModule(target, verbose=verbose)
    dns_output = dns.enumerate()
    print(dns_output)
    report.add_module_data('DNS', dns_output)

    # Subdomain Enumeration
    print("[*] Running subdomain enumeration...")
    subdomains = SubdomainModule(target, verbose=verbose)
    subdomain_output = subdomains.enumerate()
    print(subdomain_output)
    report.add_module_data('Subdomains', subdomain_output)

    # Port Scanning
    print("[*] Running port scan (top 100 ports)...")
    scanner = PortScanner(target, verbose=verbose)
    port_output = scanner.scan_top_ports(100)
    print(port_output)
    report.add_module_data('Port Scan', port_output)

    # Generate reports
    print("\n[*] Generating reports...")
    html_path = report.generate_html()
    txt_path = report.generate_txt()

    print(f"\n[✓] Reconnaissance complete!")
    print(f"[+] HTML Report: {html_path}")
    print(f"[+] TXT Report: {txt_path}")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Professional Reconnaissance Tool for Penetration Testing',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s example.com                 # Run all modules
  %(prog)s -t example.com --whois      # WHOIS lookup only
  %(prog)s -t example.com --dns        # DNS enumeration
  %(prog)s -t example.com --subs       # Subdomain enumeration
  %(prog)s -t example.com --ports      # Port scanning
  %(prog)s -t example.com -v           # Verbose output
  %(prog)s -t example.com --all -o ./my_reports  # Custom output directory
        """
    )

    # Target argument
    parser.add_argument(
        'target',
        nargs='?',
        help='Target domain name'
    )

    parser.add_argument(
        '-t', '--target',
        dest='target_flag',
        help='Target domain name (alternative to positional arg)',
    )

    # Module flags
    parser.add_argument(
        '--whois',
        action='store_true',
        help='WHOIS lookup only',
    )

    parser.add_argument(
        '--dns',
        action='store_true',
        help='DNS enumeration only',
    )

    parser.add_argument(
        '--subs',
        action='store_true',
        help='Subdomain enumeration only',
    )

    parser.add_argument(
        '--ports',
        action='store_true',
        help='Port scanning only',
    )

    parser.add_argument(
        '--all',
        action='store_true',
        help='Run all modules (default behavior)',
    )

    # Options
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Verbose output (debug logging)',
    )

    parser.add_argument(
        '-o', '--output',
        default='./reports',
        help='Output directory for reports (default: ./reports)',
    )

    args = parser.parse_args()

    # Resolve target
    target = args.target or args.target_flag

    if not target:
        parser.print_help()
        print("\n[!] Error: No target specified")
        sys.exit(1)

    # Setup logging
    setup_logging(args.verbose)

    # Determine which modules to run
    if args.whois:
        print(f"\n[*] WHOIS Lookup: {target}\n")
        whois = WhoisModule(target, verbose=args.verbose)
        print(whois.lookup())

    elif args.dns:
        print(f"\n[*] DNS Enumeration: {target}\n")
        dns = DNSModule(target, verbose=args.verbose)
        print(dns.enumerate())

    elif args.subs:
        print(f"\n[*] Subdomain Enumeration: {target}\n")
        subdomains = SubdomainModule(target, verbose=args.verbose)
        print(subdomains.enumerate())

    elif args.ports:
        print(f"\n[*] Port Scanning: {target}\n")
        scanner = PortScanner(target, verbose=args.verbose)
        print(scanner.scan_top_ports())

    else:
        # Default: run all modules
        run_all_modules(target, verbose=args.verbose, output_dir=args.output)


if __name__ == '__main__':
    main()