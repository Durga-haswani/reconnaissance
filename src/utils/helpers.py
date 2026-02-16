"""
Helper Functions for Recon Tool
Common utilities used across modules
"""

import re
import socket
from datetime import datetime
from typing import Optional, List
from urllib.parse import urlparse


def is_valid_domain(domain: str) -> bool:
    """
    Validate domain name format
    
    Args:
        domain: Domain name to validate
    
    Returns:
        True if valid domain, False otherwise
    """
    pattern = r'^(?:[a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,}$'
    return bool(re.match(pattern, domain))


def is_valid_ip(ip: str) -> bool:
    """
    Validate IP address format
    
    Args:
        ip: IP address to validate
    
    Returns:
        True if valid IP, False otherwise
    """
    try:
        socket.inet_aton(ip)
        return True
    except socket.error:
        return False


def resolve_domain(domain: str) -> Optional[str]:
    """
    Resolve domain to IP address
    
    Args:
        domain: Domain name to resolve
    
    Returns:
        IP address or None if resolution fails
    """
    try:
        return socket.gethostbyname(domain)
    except socket.gaierror:
        return None


def parse_port_range(port_string: str) -> List[int]:
    """
    Parse port range string to list of ports
    
    Args:
        port_string: Port range (e.g., "80,443,8000-8010")
    
    Returns:
        List of port numbers
    """
    ports = []
    
    for part in port_string.split(','):
        part = part.strip()
        
        if '-' in part:
            # Range of ports
            try:
                start, end = map(int, part.split('-'))
                ports.extend(range(start, end + 1))
            except ValueError:
                continue
        else:
            # Single port
            try:
                ports.append(int(part))
            except ValueError:
                continue
    
    return sorted(set(ports))


def get_timestamp() -> str:
    """
    Get current timestamp in readable format
    
    Returns:
        Formatted timestamp string
    """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def sanitize_url(url: str) -> str:
    """
    Sanitize and format URL
    
    Args:
        url: URL to sanitize
    
    Returns:
        Sanitized URL
    """
    if not url.startswith(('http://', 'https://')):
        url = 'http://' + url
    return url


def extract_domain(url: str) -> Optional[str]:
    """
    Extract domain from URL
    
    Args:
        url: URL to parse
    
    Returns:
        Domain name or None
    """
    try:
        parsed = urlparse(sanitize_url(url))
        return parsed.netloc
    except Exception:
        return None


def clean_string(text: str) -> str:
    """
    Clean and normalize string
    
    Args:
        text: Text to clean
    
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Remove extra whitespace
    text = ' '.join(text.split())
    
    # Remove null bytes
    text = text.replace('\x00', '')
    
    return text.strip()


def format_bytes(size: int) -> str:
    """
    Format bytes to human-readable size
    
    Args:
        size: Size in bytes
    
    Returns:
        Formatted size string
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} PB"


def is_port_open(host: str, port: int, timeout: int = 2) -> bool:
    """
    Check if a port is open on a host
    
    Args:
        host: Target host
        port: Port number
        timeout: Connection timeout in seconds
    
    Returns:
        True if port is open, False otherwise
    """
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((host, port))
        sock.close()
        return result == 0
    except Exception:
        return False


def truncate_text(text: str, max_length: int = 100) -> str:
    """
    Truncate text to maximum length
    
    Args:
        text: Text to truncate
        max_length: Maximum length
    
    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."