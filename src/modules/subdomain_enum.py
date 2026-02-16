"""Subdomain enumeration module"""

import socket
import json
import requests
from typing import Dict, List


def enumerate(target: str, logger) -> Dict[str, List[str]]:
    """
    Enumerate subdomains using crt.sh and DNS brute force.
    
    Args:
        target: Target domain
        logger: Logger instance
        
    Returns:
        Dictionary with discovered subdomains
    """
    subdomains = {
        'crt_sh': [],
        'dns_bruteforce': [],
        'total_unique': []
    }
    
    # Certificate Transparency
    try:
        logger.debug("Querying crt.sh")
        url = f"https://crt.sh/?q=%.{target}&output=json"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            for entry in data:
                name = entry.get('name_value', '').lower()
                for subdomain in name.split('\n'):
                    subdomain = subdomain.strip()
                    if subdomain and subdomain.endswith(target):
                        subdomains['crt_sh'].append(subdomain)
            
            subdomains['crt_sh'] = sorted(list(set(subdomains['crt_sh'])))
            logger.info(f"[+] Found {len(subdomains['crt_sh'])} subdomains from crt.sh")
    
    except Exception as e:
        logger.warning(f"crt.sh query failed: {str(e)}")
    
    # DNS brute force
    common_subs = [
        'www', 'mail', 'ftp', 'smtp', 'pop', 'imap', 'webmail',
        'admin', 'test', 'dev', 'staging', 'api', 'blog', 'shop',
        'vpn', 'remote', 'support', 'portal', 'mx', 'ns1', 'ns2',
        'cpanel', 'whm', 'dns', 'secure', 'beta', 'mobile'
    ]
    
    logger.debug("Performing DNS brute force")
    for sub in common_subs:
        subdomain = f"{sub}.{target}"
        try:
            socket.gethostbyname(subdomain)
            subdomains['dns_bruteforce'].append(subdomain)
            logger.debug(f"Found: {subdomain}")
        except socket.gaierror:
            pass
    
    if subdomains['dns_bruteforce']:
        logger.info(f"[+] Found {len(subdomains['dns_bruteforce'])} subdomains via DNS")
    
    # Combine
    all_subs = set(subdomains['crt_sh'] + subdomains['dns_bruteforce'])
    subdomains['total_unique'] = sorted(list(all_subs))
    
    logger.info(f"[+] Total unique subdomains: {len(subdomains['total_unique'])}")
    return subdomains