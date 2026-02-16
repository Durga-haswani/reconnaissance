"""DNS enumeration module"""

import socket
import dns.resolver
from typing import Dict, List


def enumerate(target: str, logger) -> Dict[str, List[str]]:
    """
    Enumerate DNS records for target domain.
    
    Args:
        target: Target domain
        logger: Logger instance
        
    Returns:
        Dictionary with DNS records by type
    """
    records = {
        'A': [],
        'AAAA': [],
        'MX': [],
        'TXT': [],
        'NS': [],
        'CNAME': [],
        'SOA': []
    }
    
    record_types = ['A', 'AAAA', 'MX', 'TXT', 'NS', 'CNAME', 'SOA']
    
    for record_type in record_types:
        try:
            logger.debug(f"Querying {record_type} records")
            answers = dns.resolver.resolve(target, record_type, lifetime=10)
            
            for rdata in answers:
                if record_type == 'MX':
                    records[record_type].append(f"{rdata.preference} {rdata.exchange}")
                elif record_type == 'SOA':
                    records[record_type].append(f"{rdata.mname} {rdata.rname}")
                else:
                    records[record_type].append(str(rdata))
            
            logger.debug(f"Found {len(records[record_type])} {record_type} records")
            
        except dns.resolver.NoAnswer:
            logger.debug(f"No {record_type} records found")
        except dns.resolver.NXDOMAIN:
            logger.warning(f"Domain {target} does not exist")
            break
        except dns.resolver.Timeout:
            logger.warning(f"DNS timeout for {record_type}")
        except Exception as e:
            logger.debug(f"Error querying {record_type}: {str(e)}")
    
    # Resolve IP
    try:
        ip = socket.gethostbyname(target)
        records['resolved_ip'] = ip
        logger.info(f"[+] Resolved {target} to {ip}")
    except socket.gaierror:
        logger.warning(f"Could not resolve {target}")
        records['resolved_ip'] = None
    
    logger.info(f"[+] DNS enumeration completed")
    return records