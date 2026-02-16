"""Banner grabbing module"""

import socket
from typing import Dict, List


def grab(target: str, ports: List[int], logger) -> Dict[int, str]:
    """
    Grab banners from open ports.
    
    Args:
        target: Target IP or domain
        ports: List of open ports
        logger: Logger instance
        
    Returns:
        Dictionary mapping port to banner
    """
    # Resolve target
    try:
        resolved_ip = socket.gethostbyname(target)
    except socket.gaierror:
        resolved_ip = target
    
    banners = {}
    
    for port in ports[:10]:  # Limit to first 10
        try:
            logger.debug(f"Grabbing banner from port {port}")
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3)
            sock.connect((resolved_ip, port))
            
            # Send HTTP request for web ports
            if port in [80, 443, 8080, 8443]:
                sock.send(b'HEAD / HTTP/1.0\r\n\r\n')
            
            # Receive banner
            banner = sock.recv(1024).decode('utf-8', errors='ignore').strip()
            
            if banner:
                banners[port] = banner
                logger.info(f"[+] Banner from port {port}: {banner[:50]}...")
            
            sock.close()
            
        except Exception as e:
            logger.debug(f"Failed to grab banner from {port}: {str(e)}")
    
    return banners