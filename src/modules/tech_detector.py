"""Technology detection module"""

import requests
from typing import Dict, Any


def detect(target: str, logger) -> Dict[str, Any]:
    """
    Detect web technologies from HTTP headers and content.
    
    Args:
        target: Target domain
        logger: Logger instance
        
    Returns:
        Dictionary with detected technologies
    """
    technologies = {
        'server': None,
        'headers': {},
        'frameworks': [],
        'cms': None,
        'cookies': []
    }
    
    try:
        for scheme in ['https', 'http']:
            url = f"{scheme}://{target}"
            
            try:
                logger.debug(f"Detecting technologies from {url}")
                response = requests.get(
                    url,
                    timeout=10,
                    allow_redirects=True,
                    verify=False
                )
                
                # Headers
                technologies['headers'] = dict(response.headers)
                
                # Server
                if 'Server' in response.headers:
                    technologies['server'] = response.headers['Server']
                    logger.info(f"[+] Server: {technologies['server']}")
                
                # Analyze headers
                _analyze_headers(response.headers, technologies, logger)
                
                # Analyze HTML
                _analyze_html(response.text, technologies, logger)
                
                # Cookies
                technologies['cookies'] = [
                    {'name': c.name, 'domain': c.domain}
                    for c in response.cookies
                ]
                
                break
                
            except requests.exceptions.SSLError:
                continue
            except requests.exceptions.RequestException:
                continue
    
    except Exception as e:
        logger.error(f"Technology detection failed: {str(e)}")
    
    return technologies


def _analyze_headers(headers: dict, technologies: dict, logger) -> None:
    """Analyze HTTP headers for technologies"""
    if 'X-Powered-By' in headers:
        technologies['frameworks'].append(headers['X-Powered-By'])
        logger.info(f"[+] Framework: {headers['X-Powered-By']}")
    
    if 'X-AspNet-Version' in headers:
        technologies['frameworks'].append(f"ASP.NET {headers['X-AspNet-Version']}")
    
    if 'X-Powered-By' in headers and 'PHP' in headers['X-Powered-By']:
        technologies['frameworks'].append('PHP')


def _analyze_html(html: str, technologies: dict, logger) -> None:
    """Analyze HTML content for technologies"""
    html_lower = html.lower()
    
    # CMS detection
    if 'wp-content' in html_lower or 'wordpress' in html_lower:
        technologies['cms'] = 'WordPress'
        logger.info("[+] CMS: WordPress")
    elif 'joomla' in html_lower:
        technologies['cms'] = 'Joomla'
        logger.info("[+] CMS: Joomla")
    elif 'drupal' in html_lower:
        technologies['cms'] = 'Drupal'
        logger.info("[+] CMS: Drupal")
    
    # Framework detection
    if 'react' in html_lower or 'reactjs' in html_lower:
        technologies['frameworks'].append('React')
    
    if 'ng-' in html_lower or 'angular' in html_lower:
        technologies['frameworks'].append('Angular')
    
    if 'vue' in html_lower:
        technologies['frameworks'].append('Vue.js')