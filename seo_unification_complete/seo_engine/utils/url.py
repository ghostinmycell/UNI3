"""
URL manipulation utilities
"""
from urllib.parse import urlparse, urljoin, urlunparse
from typing import Tuple

def normalize_url(url: str) -> str:
    """Normalize URL (remove fragments, add scheme if missing)"""
    if not url:
        return ""
    
    # Add scheme if missing
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    parsed = urlparse(url)
    
    # Remove fragment
    normalized = urlunparse((
        parsed.scheme,
        parsed.netloc,
        parsed.path,
        parsed.params,
        parsed.query,
        ''  # No fragment
    ))
    
    return normalized

def extract_domain(url: str) -> str:
    """Extract domain from URL"""
    parsed = urlparse(normalize_url(url))
    return parsed.netloc

def extract_root_domain(url: str) -> str:
    """Extract root domain (without subdomain)"""
    domain = extract_domain(url)
    parts = domain.split('.')
    
    # Handle cases like co.uk, com.au
    if len(parts) >= 3 and parts[-2] in ['co', 'com', 'org', 'net', 'ac', 'gov']:
        return '.'.join(parts[-3:])
    elif len(parts) >= 2:
        return '.'.join(parts[-2:])
    
    return domain

def is_internal_link(url: str, base_domain: str) -> bool:
    """Check if URL is internal to base domain"""
    if not url:
        return False
    
    url_domain = extract_domain(url)
    return url_domain == base_domain or url_domain.endswith('.' + base_domain)

def make_absolute(url: str, base_url: str) -> str:
    """Convert relative URL to absolute"""
    if not url:
        return ""
    
    return urljoin(base_url, url)

def get_url_parts(url: str) -> Tuple[str, str, str]:
    """Get (scheme, domain, path) from URL"""
    parsed = urlparse(normalize_url(url))
    return parsed.scheme, parsed.netloc, parsed.path
