"""Port scanning module"""

import socket
import subprocess
import xml.etree.ElementTree as ET
from typing import List, Dict, Any, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed


def scan(target: str, port_range: str, logger) -> List[Dict[str, Any]]:
    """
    Scan ports on target using nmap or socket fallback.
    
    Args:
        target: Target IP or domain
        port_range: Port range to scan
        logger: Logger instance
        
    Returns:
        List of dictionaries with port information
    """
    # Resolve target
    try:
        resolved_ip = socket.gethostbyname(target)
        logger.debug(f"Resolved {target} to {resolved_ip}")
    except socket.gaierror:
        logger.warning(f"Could not resolve {target}")
        resolved_ip = target
    
    # Try nmap first
    nmap_results = _nmap_scan(resolved_ip, port_range, logger)
    if nmap_results:
        return nmap_results
    
    # Fallback to socket scan
    logger.info("Using socket-based scanning")
    return _socket_scan(resolved_ip, port_range, logger)


def _nmap_scan(target: str, port_range: str, logger) -> Optional[List[Dict[str, Any]]]:
    """Scan using nmap"""
    try:
        subprocess.run(['nmap', '--version'], capture_output=True, timeout=5)
        
        logger.info(f"[*] Using Nmap for port scanning")
        cmd = [
            'nmap', '-p', port_range,
            '-sV', '--open', '-T4',
            '-oX', '-',
            target
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        if result.returncode != 0:
            return None
        
        return _parse_nmap_xml(result.stdout, logger)
        
    except Exception as e:
        logger.debug(f"Nmap not available: {str(e)}")
        return None


def _parse_nmap_xml(xml_output: str, logger) -> List[Dict[str, Any]]:
    """Parse nmap XML output"""
    ports = []
    
    try:
        root = ET.fromstring(xml_output)
        for host in root.findall('host'):
            for port in host.findall('.//port'):
                port_id = port.get('portid')
                protocol = port.get('protocol')
                state = port.find('state')
                service = port.find('service')
                
                port_info = {
                    'port': int(port_id),
                    'protocol': protocol,
                    'state': state.get('state') if state is not None else 'unknown',
                    'service': service.get('name') if service is not None else 'unknown',
                    'version': service.get('product', '') if service is not None else '',
                }
                
                ports.append(port_info)
                logger.info(f"[+] {port_id}/{protocol} - {port_info['state']} - {port_info['service']}")
    
    except ET.ParseError as e:
        logger.error(f"Failed to parse Nmap XML: {str(e)}")
    
    return ports


def _socket_scan(target: str, port_range: str, logger) -> List[Dict[str, Any]]:
    """Scan using raw sockets"""
    ports_to_scan = _parse_port_range(port_range)
    results = []
    
    logger.info(f"[*] Scanning {len(ports_to_scan)} ports")
    
    with ThreadPoolExecutor(max_workers=50) as executor:
        futures = {executor.submit(_scan_port, target, port): port for port in ports_to_scan}
        
        for future in as_completed(futures):
            port = futures[future]
            try:
                result = future.result()
                if result:
                    results.append(result)
                    logger.info(f"[+] {port}/tcp - open")
            except Exception as e:
                logger.debug(f"Error scanning {port}: {str(e)}")
    
    return sorted(results, key=lambda x: x['port'])


def _scan_port(target: str, port: int) -> Optional[Dict[str, Any]]:
    """Scan single port"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(3)
    
    try:
        result = sock.connect_ex((target, port))
        if result == 0:
            return {
                'port': port,
                'protocol': 'tcp',
                'state': 'open',
                'service': _guess_service(port),
                'version': ''
            }
    except socket.error:
        pass
    finally:
        sock.close()
    
    return None


def _parse_port_range(port_range: str) -> List[int]:
    """Parse port range string to list of ports"""
    ports = []
    
    for part in port_range.split(','):
        if '-' in part:
            start, end = map(int, part.split('-'))
            ports.extend(range(start, end + 1))
        else:
            ports.append(int(part))
    
    return sorted(list(set(ports)))


def _guess_service(port: int) -> str:
    """Guess service by port number"""
    services = {
        20: 'ftp-data', 21: 'ftp', 22: 'ssh', 23: 'telnet',
        25: 'smtp', 53: 'dns', 80: 'http', 110: 'pop3',
        143: 'imap', 443: 'https', 445: 'smb', 3306: 'mysql',
        3389: 'rdp', 5432: 'postgresql', 5900: 'vnc', 8080: 'http-proxy',
        8443: 'https-alt', 27017: 'mongodb'
    }
    return services.get(port, 'unknown')