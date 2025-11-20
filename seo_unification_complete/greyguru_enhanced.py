"""
Enhanced GreyGuru module with authority-based ref domain ranking
Add this to your project to get top 5 ref domains by authority
"""

def get_domain_authority_score(domain: str) -> int:
    """
    Calculate authority score for a domain based on observable signals
    Score range: 0-100
    """
    score = 50  # Base score
    
    # TLD Authority Bonuses
    if domain.endswith('.gov'):
        score += 50  # Government sites
    elif domain.endswith('.edu'):
        score += 45  # Educational institutions
    elif domain.endswith('.mil'):
        score += 40  # Military sites
    elif domain.endswith(('.gov.uk', '.ac.uk')):
        score += 35  # UK government/academic
    elif domain.endswith('.org'):
        score += 20  # Organizations
    elif domain.endswith(('.eu', '.int')):
        score += 15  # International/EU domains
    
    # Known High-Authority Domains (Manually curated list)
    high_authority_domains = {
        # News & Media
        'nytimes.com': 95, 'bbc.co.uk': 95, 'theguardian.com': 93,
        'cnn.com': 92, 'reuters.com': 94, 'bloomberg.com': 93,
        'wsj.com': 94, 'washingtonpost.com': 93, 'forbes.com': 90,
        'techcrunch.com': 88, 'wired.com': 87, 'theverge.com': 86,
        
        # Reference & Education
        'wikipedia.org': 98, 'britannica.com': 90, 'scholar.google.com': 95,
        'harvard.edu': 95, 'mit.edu': 95, 'stanford.edu': 95,
        
        # Tech & Developer
        'github.com': 94, 'stackoverflow.com': 92, 'mozilla.org': 89,
        'w3.org': 93, 'apache.org': 88, 'linux.org': 86,
        
        # Social & Professional
        'linkedin.com': 93, 'twitter.com': 90, 'facebook.com': 92,
        'youtube.com': 93, 'reddit.com': 90, 'medium.com': 82,
        
        # Health & Science
        'nih.gov': 98, 'cdc.gov': 97, 'who.int': 96,
        'nature.com': 94, 'science.org': 94, 'pubmed.gov': 96,
        
        # Business & Finance
        'sec.gov': 95, 'irs.gov': 94, 'federalreserve.gov': 95,
        
        # Other Major Sites
        'amazon.com': 95, 'apple.com': 94, 'microsoft.com': 94,
        'google.com': 100, 'bing.com': 90,
    }
    
    if domain in high_authority_domains:
        return high_authority_domains[domain]
    
    # Domain Structure Signals
    domain_parts = domain.split('.')
    
    # Root domain (no subdomain) often more established
    if len(domain_parts) == 2:
        score += 10
    elif len(domain_parts) > 3:
        score -= 5  # Deep subdomains less authoritative
    
    # No hyphens = more established typically
    if '-' not in domain:
        score += 5
    else:
        # Multiple hyphens = spam signal
        hyphen_count = domain.count('-')
        score -= min(hyphen_count * 3, 15)
    
    # Short domain names often more established
    domain_name = domain_parts[0]
    if len(domain_name) <= 8:
        score += 5
    elif len(domain_name) > 20:
        score -= 5
    
    # Numbers in domain (often spammy)
    if any(char.isdigit() for char in domain_name):
        score -= 8
    
    # All lowercase (proper domains)
    if domain == domain.lower():
        score += 3
    
    # Cap at 100
    return min(100, max(0, score))


def enhance_backlink_analysis(ref_domains: List[str], external_links: List[str], domain_counter: dict) -> dict:
    """
    Enhanced backlink analysis with authority scoring
    Call this in addition to your existing analyze_backlinks()
    """
    
    # Score each domain
    domain_scores = []
    for domain in ref_domains:
        authority_score = get_domain_authority_score(domain)
        link_count = domain_counter.get(domain, 0)
        
        domain_scores.append({
            'domain': domain,
            'authority_score': authority_score,
            'link_count': link_count,
            'authority_tier': get_authority_tier(authority_score)
        })
    
    # Sort by authority
    domain_scores.sort(key=lambda x: x['authority_score'], reverse=True)
    
    # Get frequency ranking
    by_frequency = sorted(domain_scores, key=lambda x: x['link_count'], reverse=True)
    
    return {
        'top_5_by_authority': domain_scores[:5],
        'top_5_by_frequency': by_frequency[:5],
        'top_10_by_authority': domain_scores[:10],
        'top_10_by_frequency': by_frequency[:10],
        'authority_distribution': get_authority_distribution(domain_scores),
        'avg_authority_score': round(sum(d['authority_score'] for d in domain_scores) / len(domain_scores), 2) if domain_scores else 0
    }


def get_authority_tier(score: int) -> str:
    """Categorize authority score into tiers"""
    if score >= 90:
        return 'Elite'
    elif score >= 80:
        return 'High'
    elif score >= 70:
        return 'Medium-High'
    elif score >= 60:
        return 'Medium'
    elif score >= 50:
        return 'Medium-Low'
    elif score >= 40:
        return 'Low'
    else:
        return 'Very Low'


def get_authority_distribution(domain_scores: list) -> dict:
    """Get distribution of domains across authority tiers"""
    distribution = {
        'Elite': 0,
        'High': 0,
        'Medium-High': 0,
        'Medium': 0,
        'Medium-Low': 0,
        'Low': 0,
        'Very Low': 0
    }
    
    for domain_data in domain_scores:
        tier = domain_data['authority_tier']
        distribution[tier] += 1
    
    return distribution


# USAGE EXAMPLE:
"""
from collections import Counter

# After you have ref_domains and external_links from your existing code:
domain_counter = Counter()
for link in external_links:
    root = extract_root_domain(link)
    if root:
        domain_counter[root] += 1

# Get enhanced analysis
enhanced = enhance_backlink_analysis(ref_domains, external_links, domain_counter)

print("Top 5 Domains by Authority:")
for d in enhanced['top_5_by_authority']:
    print(f"  {d['domain']} - Score: {d['authority_score']} ({d['authority_tier']}) - {d['link_count']} links")

print("\nTop 5 Domains by Frequency:")
for d in enhanced['top_5_by_frequency']:
    print(f"  {d['domain']} - {d['link_count']} links - Authority: {d['authority_score']}")
"""
