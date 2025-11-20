"""
GreyGuru - Authority estimation, backlink analysis, and tech stack detection
Estimates Domain Rating (DR), Domain Authority (DA), and related metrics
"""
from typing import Dict, List, Set
from collections import Counter
from ..unified.registry import register_module
from ..utils.url import extract_root_domain

@register_module(
    name='greyguru',
    description='Authority estimation, backlink intelligence, and tech stack analysis',
    priority=30
)
def analyze(domain: str, soup, raw_html: str, context: Dict) -> Dict:
    """Run GreyGuru analysis"""
    
    # Get external links from context
    external_links = context.get('links', {}).get('external_links', [])
    internal_links = context.get('links', {}).get('internal_links', [])
    
    # Analyze backlinks
    ref_domains = extract_ref_domains(external_links)
    backlink_metrics = analyze_backlinks(ref_domains, external_links)
    
    # Estimate authority
    authority = estimate_authority(
        ref_domains=len(ref_domains),
        external_links=len(external_links),
        internal_links=len(internal_links),
        context=context
    )
    
    # Tech stack
    tech_stack = analyze_tech_stack(soup, raw_html)
    
    # Speed estimation
    speed = estimate_speed(raw_html, soup)
    
    return {
        'backlinks': backlink_metrics,
        'authority': authority,
        'tech_stack': tech_stack,
        'performance': speed
    }

def extract_ref_domains(external_links: List[str]) -> List[str]:
    """Extract unique referring root domains"""
    domains = set()
    
    for link in external_links:
        try:
            root = extract_root_domain(link)
            if root:
                domains.add(root)
        except:
            pass
    
    return list(domains)

def analyze_backlinks(ref_domains: List[str], external_links: List[str]) -> Dict:
    """Analyze backlink patterns"""
    
    # Count links per domain
    domain_counter = Counter()
    for link in external_links:
        try:
            root = extract_root_domain(link)
            if root:
                domain_counter[root] += 1
        except:
            pass
    
    # Top referring domains by frequency
    top_by_frequency = [
        {'domain': domain, 'link_count': count}
        for domain, count in domain_counter.most_common(10)
    ]
    
    # Categorize by TLD
    tld_distribution = {}
    for domain in ref_domains:
        tld = domain.split('.')[-1] if '.' in domain else 'unknown'
        tld_distribution[tld] = tld_distribution.get(tld, 0) + 1
    
    # Authority TLDs
    gov_count = sum(1 for d in ref_domains if d.endswith('.gov'))
    edu_count = sum(1 for d in ref_domains if d.endswith('.edu'))
    org_count = sum(1 for d in ref_domains if d.endswith('.org'))
    
    return {
        'total_ref_domains': len(ref_domains),
        'total_external_links': len(external_links),
        'top_ref_domains': top_by_frequency,
        'tld_distribution': tld_distribution,
        'authority_tlds': {
            'gov': gov_count,
            'edu': edu_count,
            'org': org_count
        },
        'link_diversity': round(len(ref_domains) / len(external_links), 3) if external_links else 0
    }

def estimate_authority(
    ref_domains: int,
    external_links: int,
    internal_links: int,
    context: Dict
) -> Dict:
    """
    Estimate authority metrics (DR, DA, PA)
    Based on observable signals only - not actual DR/DA
    """
    
    # Base score from ref domains (logarithmic)
    import math
    
    ref_score = 0
    if ref_domains > 0:
        ref_score = min(100, math.log(ref_domains + 1) * 15)
    
    # Link diversity bonus
    diversity = ref_domains / external_links if external_links > 0 else 0
    diversity_bonus = diversity * 10
    
    # Content quality signals from context
    word_count = context.get('basic', {}).get('word_count', 0)
    content_bonus = min(15, word_count / 100) if word_count > 0 else 0
    
    # Internal link structure bonus
    internal_bonus = min(10, internal_links / 5) if internal_links > 0 else 0
    
    # Calculate estimates
    local_dr = min(100, ref_score + diversity_bonus)
    domain_authority_est = min(100, ref_score + diversity_bonus + content_bonus)
    page_authority_est = min(100, ref_score + diversity_bonus + content_bonus + internal_bonus)
    
    # Trust flow estimate (based on authority TLDs and diversity)
    trust_flow = min(100, (diversity * 50) + (ref_domains * 2))
    
    # Citation flow estimate (based on raw link count)
    citation_flow = min(100, math.log(external_links + 1) * 10)
    
    return {
        'local_dr': round(local_dr, 2),
        'domain_authority_est': round(domain_authority_est, 2),
        'page_authority_est': round(page_authority_est, 2),
        'trust_flow_est': round(trust_flow, 2),
        'citation_flow_est': round(citation_flow, 2),
        'explanation': 'Estimates based on observable signals only - not official metrics'
    }

def analyze_tech_stack(soup, raw_html: str) -> Dict:
    """Detect technology stack"""
    tech = {
        'cms': None,
        'server': None,
        'frameworks': [],
        'libraries': [],
        'analytics': [],
        'tag_managers': [],
        'cdn': [],
        'ssl': True  # Assume HTTPS
    }
    
    html_lower = raw_html.lower()
    
    # CMS Detection
    cms_signals = {
        'WordPress': ['wp-content', 'wp-includes', 'wordpress'],
        'Shopify': ['shopify.com', 'cdn.shopify'],
        'Wix': ['wix.com', 'parastorage'],
        'Squarespace': ['squarespace'],
        'Drupal': ['drupal'],
        'Joomla': ['joomla'],
        'Webflow': ['webflow'],
        'Woocommerce': ['woocommerce']
    }
    
    for cms_name, signals in cms_signals.items():
        if any(signal in html_lower for signal in signals):
            tech['cms'] = cms_name
            break
    
    # Check meta generator
    if not tech['cms']:
        generator = soup.find('meta', attrs={'name': 'generator'})
        if generator:
            tech['cms'] = generator.get('content', '').split()[0]
    
    # JavaScript Frameworks
    framework_signals = {
        'React': ['react', '_react'],
        'Vue': ['vue.js', 'vuejs'],
        'Angular': ['angular', 'ng-'],
        'jQuery': ['jquery'],
        'Next.js': ['next.js', '_next'],
        'Gatsby': ['gatsby'],
        'Svelte': ['svelte']
    }
    
    for framework, signals in framework_signals.items():
        if any(signal in html_lower for signal in signals):
            tech['frameworks'].append(framework)
    
    # Libraries
    library_signals = {
        'Bootstrap': ['bootstrap'],
        'Tailwind': ['tailwind'],
        'Font Awesome': ['font-awesome', 'fontawesome'],
        'Lodash': ['lodash'],
        'Moment.js': ['moment.js']
    }
    
    for library, signals in library_signals.items():
        if any(signal in html_lower for signal in signals):
            tech['libraries'].append(library)
    
    # Analytics
    analytics_signals = {
        'Google Analytics': ['google-analytics', 'gtag'],
        'Google Analytics 4': ['ga4', 'g-tag'],
        'Facebook Pixel': ['facebook.com/tr', 'fbq('],
        'Hotjar': ['hotjar'],
        'Mixpanel': ['mixpanel'],
        'Segment': ['segment.com']
    }
    
    for tool, signals in analytics_signals.items():
        if any(signal in html_lower for signal in signals):
            tech['analytics'].append(tool)
    
    # Tag Managers
    if 'googletagmanager' in html_lower:
        tech['tag_managers'].append('Google Tag Manager')
    if 'tealiumiq' in html_lower:
        tech['tag_managers'].append('Tealium')
    
    # CDN Detection
    cdn_signals = {
        'Cloudflare': ['cloudflare', 'cdnjs.cloudflare'],
        'Amazon CloudFront': ['cloudfront.net'],
        'Akamai': ['akamai'],
        'Fastly': ['fastly.net'],
        'jsDelivr': ['jsdelivr']
    }
    
    for cdn, signals in cdn_signals.items():
        if any(signal in html_lower for signal in signals):
            tech['cdn'].append(cdn)
    
    return tech

def estimate_speed(raw_html: str, soup) -> Dict:
    """Estimate performance metrics"""
    
    # HTML size
    html_size_kb = len(raw_html) / 1024
    
    # Resource counts
    scripts = len(soup.find_all('script'))
    stylesheets = len(soup.find_all('link', rel='stylesheet'))
    images = len(soup.find_all('img'))
    
    # Simple speed score (0-100, higher is better)
    speed_score = 100
    
    if html_size_kb > 100:
        speed_score -= 20
    if html_size_kb > 300:
        speed_score -= 20
    
    if scripts > 10:
        speed_score -= 10
    if scripts > 20:
        speed_score -= 10
    
    if images > 50:
        speed_score -= 10
    
    speed_score = max(0, speed_score)
    
    return {
        'html_size_kb': round(html_size_kb, 2),
        'script_count': scripts,
        'stylesheet_count': stylesheets,
        'image_count': images,
        'estimated_speed_score': speed_score,
        'note': 'Rough estimate based on resource counts - not actual load time'
    }
