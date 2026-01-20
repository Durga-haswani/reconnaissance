# Recon Tool - Custom Reconnaissance Framework

**ITSOLERA Cyber Department**
*Summer Internship Task - Offensive Security*

A lightweight, modular reconnaissance tool for automated information gathering during penetration testing engagements.

---

## Features

### Passive Reconnaissance
- WHOIS Lookup - Domain registration and ownership information
- DNS Enumeration - A, MX, TXT, NS, CNAME records
- Subdomain Discovery - crt.sh, AlienVault OTX integration

### Active Reconnaissance
- Port Scanning - Multi-threaded nmap integration
- Banner Grabbing - Service version detection
- Technology Detection - Web stack fingerprinting

### Reporting
- Multiple Formats - TXT and HTML reports
- Detailed Logging - Configurable verbosity
- Timestamped Results - Complete audit trail

---

## Quick Start

### Installation (Windows)

1. Clone the repository:
`powershell
git clone https://github.com/yourusername/recon-tool.git
cd recon-tool
`

2. Run setup (auto-installs everything):
`powershell
.\setup.ps1
`

3. Activate virtual environment:
`powershell
.\venv\Scripts\Activate.ps1
`

---

## Usage

### Basic Usage

**Full scan:**
`powershell
python src\main.py -t example.com --all
`

**Passive recon only:**
`powershell
python src\main.py -t example.com --whois --dns --subdomains
`

**Active recon only:**
`powershell
python src\main.py -t example.com --portscan --banner --tech
`

### Module-Specific Usage

**WHOIS lookup:**
`powershell
python src\main.py -t example.com --whois
`

**DNS enumeration:**
`powershell
python src\main.py -t example.com --dns
`

**Subdomain enumeration:**
`powershell
python src\main.py -t example.com --subdomains
`

**Port scanning (custom range):**
`powershell
python src\main.py -t example.com --portscan --ports 1-1000
`

**Banner grabbing:**
`powershell
python src\main.py -t example.com --banner --ports 80,443,22
`

**Tech detection:**
`powershell
python src\main.py -t example.com --tech
`

### Reporting Options

**HTML report:**
`powershell
python src\main.py -t example.com --all --output html
`

**Text report:**
`powershell
python src\main.py -t example.com --all --output txt
`

### Verbosity Control

**Verbose mode:**
`powershell
python src\main.py -t example.com --all -v
`

**Debug mode:**
`powershell
python src\main.py -t example.com --all -vv
`

---

## Command-Line Options

`
Required:
  -t, --target TEXT       Target domain or IP address

Modules (Passive Recon):
  --whois                 Perform WHOIS lookup
  --dns                   Perform DNS enumeration
  --subdomains            Enumerate subdomains

Modules (Active Recon):
  --portscan              Perform port scanning
  --banner                Grab service banners
  --tech                  Detect web technologies

General:
  --all                   Run all reconnaissance modules
  -p, --ports TEXT        Port range (default: 1-1000)
  -o, --output TEXT       Output file path
  --format TEXT           Report format: txt or html (default: txt)
  -v, --verbose           Increase verbosity (-vv for debug)
  --timeout INT           Request timeout in seconds (default: 5)
  --threads INT           Number of threads (default: 10)
  -h, --help              Show help message
`

---

## Project Structure

`
recon-tool/
â”œâ”€â”€ src/
â”‚   â”œâ”€â”€ main.py                    # Entry point & CLI
â”‚   â”œâ”€â”€ modules/
â”‚   â”‚   â”œâ”€â”€ whois_lookup.py        # WHOIS module
â”‚   â”‚   â”œâ”€â”€ dns_enum.py            # DNS enumeration
â”‚   â”‚   â”œâ”€â”€ subdomain_enum.py      # Subdomain discovery
â”‚   â”‚   â”œâ”€â”€ port_scanner.py        # Port scanning
â”‚   â”‚   â”œâ”€â”€ banner_grabber.py      # Banner grabbing
â”‚   â”‚   â””â”€â”€ tech_detector.py       # Technology detection
â”‚   â”œâ”€â”€ utils/
â”‚   â”‚   â”œâ”€â”€ logger.py              # Logging configuration
â”‚   â”‚   â””â”€â”€ helpers.py             # Helper functions
â”‚   â””â”€â”€ reporting/
â”‚       â””â”€â”€ report_generator.py    # Report generation
â”œâ”€â”€ output/                        # Generated reports
â”œâ”€â”€ requirements.txt               # Dependencies
â””â”€â”€ README.md                      # This file
`

---

## Legal Disclaimer

**IMPORTANT**: This tool is designed for **authorized security testing and educational purposes only**.

- Always obtain **explicit written permission** before scanning any target
- Unauthorized scanning may be **illegal** in your jurisdiction
- The developers assume **no liability** for misuse of this tool
- Use responsibly and ethically

---

## References

- OWASP Recon Guide: https://owasp.org/
- Python Recon Tools: https://github.com/topics/reconnaissance
- Sublist3r: https://github.com/aboul3la/Sublist3r
- nmap Documentation: https://nmap.org/book/

---

## Contributors

**ITSOLERA Cyber Department**
- Muhammad Ahsan Ayaz - Cyber Team Lead

---

## Deadline

**Submission Date**: June 13, 2025

---

## License

MIT License

---

## Acknowledgments

Built as part of ITSOLERA's Summer Internship Program for Offensive Security.

**Happy Hacking!**
