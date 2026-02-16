"""
Logging Module for Recon Tool
Provides colored console output and configurable verbosity levels
"""

import logging
import sys
from typing import Optional
from colorama import Fore, Style, init

# Initialize colorama for Windows support
init(autoreset=True)


class ColoredFormatter(logging.Formatter):
    """Custom formatter with colored output"""
    
    COLORS = {
        'DEBUG': Fore.CYAN,
        'INFO': Fore.GREEN,
        'WARNING': Fore.YELLOW,
        'ERROR': Fore.RED,
        'CRITICAL': Fore.RED + Style.BRIGHT
    }
    
    def format(self, record):
        """Format log record with colors"""
        log_color = self.COLORS.get(record.levelname, '')
        record.levelname = f"{log_color}{record.levelname}{Style.RESET_ALL}"
        record.msg = f"{log_color}{record.msg}{Style.RESET_ALL}"
        return super().format(record)


def setup_logger(name: str = "recon-tool", verbosity: int = 0) -> logging.Logger:
    """
    Setup and configure logger with colored output
    
    Args:
        name: Logger name
        verbosity: Verbosity level (0=INFO, 1=DEBUG, 2=DEBUG with details)
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    
    # Prevent duplicate handlers
    if logger.handlers:
        return logger
    
    # Set log level based on verbosity
    if verbosity == 0:
        level = logging.INFO
    elif verbosity == 1:
        level = logging.DEBUG
    else:  # verbosity >= 2
        level = logging.DEBUG
    
    logger.setLevel(level)
    
    # Console handler with colored output
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    
    # Format
    if verbosity >= 2:
        # Detailed format with timestamp
        formatter = ColoredFormatter(
            '%(asctime)s - %(levelname)s - [%(name)s] - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
    else:
        # Simple format
        formatter = ColoredFormatter('%(levelname)s - %(message)s')
    
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger


def print_banner():
    """Print ASCII banner for the tool"""
    banner = f"""
{Fore.CYAN}╔════════════════════════════════════════════════════════════╗
║                                                            ║
║           RECON TOOL - Custom Reconnaissance               ║
║                                                            ║
║              ITSOLERA Cyber Department                     ║
║           Muhammad Ahsan Ayaz - Cyber Team Lead            ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝{Style.RESET_ALL}
"""
    print(banner)


def print_section(title: str):
    """
    Print a section header
    
    Args:
        title: Section title
    """
    print(f"\n{Fore.YELLOW}{'='*60}")
    print(f"{title.center(60)}")
    print(f"{'='*60}{Style.RESET_ALL}\n")


def print_success(message: str):
    """Print success message"""
    print(f"{Fore.GREEN}[+] {message}{Style.RESET_ALL}")


def print_info(message: str):
    """Print info message"""
    print(f"{Fore.BLUE}[*] {message}{Style.RESET_ALL}")


def print_warning(message: str):
    """Print warning message"""
    print(f"{Fore.YELLOW}[!] {message}{Style.RESET_ALL}")


def print_error(message: str):
    """Print error message"""
    print(f"{Fore.RED}[-] {message}{Style.RESET_ALL}")


def print_result(key: str, value: str, indent: int = 0):
    """
    Print a key-value result
    
    Args:
        key: Result key
        value: Result value
        indent: Indentation level
    """
    spaces = "  " * indent
    print(f"{spaces}{Fore.CYAN}{key}:{Style.RESET_ALL} {value}")