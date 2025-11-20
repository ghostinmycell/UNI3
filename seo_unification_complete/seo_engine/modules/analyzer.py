"""
Unified analyzer - Orchestrates all analysis modules
"""
from typing import Dict, Any
from bs4 import BeautifulSoup
from ..core import parser
from ..unified.registry import get_registry
from ..utils.logger import get_logger

def analyze_domain(domain: str, soup: BeautifulSoup, raw_html: str, base_url: str) -> Dict[str, Any]:
    """
    Run complete analysis on a domain
    
    Returns unified result dictionary with all module outputs
    """
    logger = get_logger()
    logger.info(f"Analyzing {domain}...")
    
    # Extract basic metrics first (needed by other modules)
    basic = parser.extract_basic(soup)
    headings = parser.extract_headings(soup)
    links = parser.extract_links(soup, base_url, domain)
    images = parser.extract_images(soup, base_url)
    meta_tags = parser.extract_meta_tags(soup)
    top_keywords = parser.extract_top_keywords(soup)
    
    # Build context dict that modules can access
    context = {
        'domain': domain,
        'base_url': base_url,
        'soup': soup,
        'basic': basic,
        'headings': headings,
        'links': links,
        'images': images,
        'meta_tags': meta_tags,
        'top_keywords': top_keywords
    }
    
    # Run all registered modules
    registry = get_registry()
    module_results = registry.analyze_all(domain, soup, raw_html, context)
    
    # Build final unified result
    result = {
        'domain': domain,
        'url': base_url,
        'analysis_version': '1.0.0',
        
        # Core metrics (always present)
        'core': {
            **basic,
            **links,
            'headings': headings,
            'images_count': len(images),
            'meta_tags_count': len(meta_tags),
            'top_keywords': [
                {'keyword': kw, 'count': count}
                for kw, count in top_keywords[:20]
            ]
        },
        
        # Module results
        **module_results
    }
    
    logger.success(f"Ã¢Å“â€œ Completed analysis for {domain}")
    
    return result

def quick_analyze(domain: str, soup: BeautifulSoup, raw_html: str) -> Dict[str, Any]:
    """Quick analysis without full module suite (for batch processing)"""
    
    base_url = f"https://{domain}"
    
    basic = parser.extract_basic(soup)
    links = parser.extract_links(soup, base_url, domain)
    
    return {
        'domain': domain,
        'url': base_url,
        'reachable': True,
        **basic,
        **{k: v for k, v in links.items() if k != 'internal_links' and k != 'external_links'}
    }
