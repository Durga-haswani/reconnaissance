#!/usr/bin/env python3
"""
Reconnaissance Tool - Professional offensive security reconnaissance suite.

Automated information gathering tool for penetration testing engagements.
Supports CLI, PySimpleGUI, and PyQt6 interfaces.

Usage:
    # CLI mode
    python main.py --help
    python main.py example.com --all

    # PySimpleGUI (simple)
    python main.py --gui simple

    # PyQt6 (professional)
    python main.py --gui pyqt6
"""

import argparse
import sys
from pathlib import Path


def main():
    """Main entry point with interface selection."""
    parser = argparse.ArgumentParser(
        description='Professional Reconnaissance Tool for Security Professionals',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py example.com              # CLI mode - all modules
  python main.py -t example.com --whois   # WHOIS only
  python main.py --gui simple             # PySimpleGUI interface
  python main.py --gui pyqt6              # PyQt6 interface (default)
  python main.py -h                       # Show full help
        """
    )

    # Interface selection
    parser.add_argument(
        '--gui',
        choices=['simple', 'pyqt6'],
        default='pyqt6',
        help='GUI interface to use (default: pyqt6)',
    )

    # For CLI mode, parse target from remaining args
    parser.add_argument('target', nargs='?', help='Target domain (CLI mode)')
    parser.add_argument('-t', '--target', dest='target_flag', help='Target domain')
    parser.add_argument('--whois', action='store_true', help='WHOIS lookup only')
    parser.add_argument('--dns', action='store_true', help='DNS enumeration')
    parser.add_argument('--subs', action='store_true', help='Subdomain enumeration')
    parser.add_argument('--ports', action='store_true', help='Port scanning')
    parser.add_argument('--all', action='store_true', help='Run all modules')
    parser.add_argument('-v', '--verbose', action='store_true', help='Verbose output')
    parser.add_argument('-o', '--output', default='./reports', help='Output directory')

    args = parser.parse_args()

    # If target is specified, run in CLI mode
    target = args.target or args.target_flag
    if target:
        from cli import main as cli_main
        # Inject arguments back into sys.argv for CLI
        cli_args = [sys.argv[0]]
        if args.verbose:
            cli_args.append('-v')
        if args.whois:
            cli_args.append('--whois')
        elif args.dns:
            cli_args.append('--dns')
        elif args.subs:
            cli_args.append('--subs')
        elif args.ports:
            cli_args.append('--ports')
        else:
            cli_args.append('--all')
        cli_args.extend(['-t', target])
        cli_args.extend(['-o', args.output])
        sys.argv = cli_args
        cli_main()
        return

    # GUI mode
    if args.gui == 'simple':
        print("[*] Starting PySimpleGUI interface...")
        from gui_simple import main as gui_simple_main
        gui_simple_main()
    else:  # pyqt6
        print("[*] Starting PyQt6 interface...")
        from gui_PyQt6 import main as gui_pyqt6_main
        gui_pyqt6_main()


if __name__ == '__main__':
    main()