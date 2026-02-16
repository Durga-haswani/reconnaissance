"""WHOIS lookup module"""

import whois
from typing import Dict, Any


def lookup(target: str, logger) -> Dict[str, Any]:
    """
    Perform WHOIS lookup on target domain.
    
    Args:
        target: Target domain
        logger: Logger instance
        
    Returns:
        Dictionary with WHOIS information
    """
    try:
        logger.debug(f"Performing WHOIS lookup for {target}")
        w = whois.whois(target)

        # Normalize domain_name which may be a string or list/tuple
        dn = None
        if w.domain_name:
            if isinstance(w.domain_name, str):
                dn = w.domain_name
            else:
                try:
                    dn = w.domain_name[0]
                except Exception:
                    dn = None

        result = {
            'domain_name': dn,
            'registrar': w.registrar,
            'creation_date': str(w.creation_date) if w.creation_date else None,
            'expiration_date': str(w.expiration_date) if w.expiration_date else None,
            'name_servers': w.name_servers if w.name_servers else [],
            'status': w.status if w.status else [],
            'emails': w.emails if w.emails else [],
            'organization': w.org if hasattr(w, 'org') else None,
        }
        
        logger.info(f"[+] WHOIS lookup completed")
        return result
        
    except Exception as e:
        logger.error(f"[-] WHOIS lookup failed: {str(e)}")
        return {'error': str(e)}