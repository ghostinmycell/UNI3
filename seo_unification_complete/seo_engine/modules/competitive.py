"""
Competitive Intelligence - Reverse engineering and competitor insights
"""
from typing import Dict, List
from collections import Counter
import re
from ..unified.registry import register_module

@register_module(
    name='competitive',
    description='Competitive intelligence and reverse engineering',
    priority=40
)
def analyze(domain: str, soup, raw_html: str, context: Dict) -> Dict:
    """Run competitive intelligence analysis"""
    
    return {
        'target_keywords': extract_target_keywords(soup, context),
        'content_strategy': analyze_content_strategy(soup, context),
        'conversion_elements': find_conversion_elements(soup),
        'competitive_advantages': identify_advantages(soup, raw_html, context),
        'opportunities': find_opportunities(soup, raw_html, context)
    }

def extract_target_keywords(soup, context: Dict) -> Dict:
    """Reverse engineer target keywords from page structure"""
    
    keywords = {
        'primary': [],
        'secondary': [],
        'long_tail': []
    }
    
    # Title keywords (highest weight)
    title = context.get('basic', {}).get('title', '').lower()
    if title:
        title_words = re.findall(r'\b\w{4,}\b', title)
        keywords['primary'].extend(title_words[:3])
    
    # H1 keywords
    headings = context.get('headings', {})
    h1_list = headings.get('h1', [])
    for h1 in h1_list:
        h1_words = re.findall(r'\b\w{4,}\b', h1.lower())
        keywords['primary'].extend(h1_words[:2])
    
    # Meta description keywords
    meta_desc = context.get('basic', {}).get('meta_description', '').lower()
    if meta_desc:
        desc_words = re.findall(r'\b\w{4,}\b', meta_desc)
        keywords['secondary'].extend(desc_words[:5])
    
    # H2 keywords
    h2_list = headings.get('h2', [])
    for h2 in h2_list[:5]:
        h2_words = re.findall(r'\b\w{4,}\b', h2.lower())
        keywords['secondary'].extend(h2_words)
    
    # URL slugs
    domain_name = context.get('domain', '')
    if domain_name:
        url_keywords = re.findall(r'\b\w{4,}\b', domain_name.lower())
        keywords['primary'].extend(url_keywords)
    
    # Deduplicate and count
    stopwords = {'home', 'about', 'contact', 'services', 'page', 'site'}
    
    primary_counter = Counter(k for k in keywords['primary'] if k not in stopwords)
    secondary_counter = Counter(k for k in keywords['secondary'] if k not in stopwords)
    
    return {
        'primary_targets': [
            {'keyword': k, 'signals': v}
            for k, v in primary_counter.most_common(10)
        ],
        'secondary_targets': [
            {'keyword': k, 'signals': v}
            for k, v in secondary_counter.most_common(15)
        ]
    }

def analyze_content_strategy(soup, context: Dict) -> Dict:
    """Analyze content structure and strategy"""
    
    headings = context.get('headings', {})
    word_count = context.get('basic', {}).get('word_count', 0)
    
    # Content depth
    h2_count = len(headings.get('h2', []))
    h3_count = len(headings.get('h3', []))
    
    content_depth = 'shallow'
    if word_count > 1500 and h2_count >= 5:
        content_depth = 'comprehensive'
    elif word_count > 800 and h2_count >= 3:
        content_depth = 'moderate'
    
    # Content type
    content_type = 'informational'
    if any(word in context.get('basic', {}).get('title', '').lower() for word in ['buy', 'book', 'schedule', 'contact']):
        content_type = 'transactional'
    
    # Topic clusters
    h2_topics = [h2.lower() for h2 in headings.get('h2', [])]
    
    return {
        'content_depth': content_depth,
        'content_type': content_type,
        'word_count': word_count,
        'section_count': h2_count,
        'subsection_count': h3_count,
        'topic_clusters': h2_topics[:10]
    }

def find_conversion_elements(soup) -> Dict:
    """Identify conversion-focused elements"""
    
    conversion = {
        'ctas': [],
        'forms': 0,
        'phone_links': 0,
        'email_links': 0,
        'booking_widgets': False,
        'chat_widgets': False
    }
    
    # Find CTAs
    cta_patterns = ['schedule', 'book', 'call', 'contact', 'get started', 'sign up', 'free', 'consultation']
    
    for link in soup.find_all('a'):
        text = link.get_text(strip=True).lower()
        if any(pattern in text for pattern in cta_patterns):
            conversion['ctas'].append(link.get_text(strip=True))
    
    # Forms
    conversion['forms'] = len(soup.find_all('form'))
    
    # Phone links
    conversion['phone_links'] = len(soup.find_all('a', href=re.compile(r'^tel:')))
    
    # Email links
    conversion['email_links'] = len(soup.find_all('a', href=re.compile(r'^mailto:')))
    
    # Booking/chat widgets (basic detection)
    text = soup.get_text().lower()
    if any(word in text for word in ['calendly', 'acuity', 'schedulicity']):
        conversion['booking_widgets'] = True
    if any(word in text for word in ['intercom', 'drift', 'livechat', 'zendesk']):
        conversion['chat_widgets'] = True
    
    return conversion

def identify_advantages(soup, raw_html: str, context: Dict) -> List[str]:
    """Identify competitive advantages this site demonstrates"""
    
    advantages = []
    
    # Schema markup
    ninja_data = context.get('ninja', {})
    if ninja_data.get('schema', {}).get('schema_types'):
        advantages.append('Rich schema markup implemented')
    
    # Strong internal linking
    internal_count = context.get('links', {}).get('internal_link_count', 0)
    if internal_count > 20:
        advantages.append(f'Strong internal linking ({internal_count} links)')
    
    # Comprehensive content
    word_count = context.get('basic', {}).get('word_count', 0)
    if word_count > 1500:
        advantages.append(f'Comprehensive content ({word_count} words)')
    
    # Mobile optimized
    meta_tags = ninja_data.get('meta', {}).get('meta_tags', {})
    if 'viewport' in meta_tags:
        advantages.append('Mobile-responsive design')
    
    # Social proof
    if 'testimonial' in raw_html.lower() or 'review' in raw_html.lower():
        advantages.append('Includes testimonials/reviews')
    
    # Fast loading indicators
    greyguru = context.get('greyguru', {})
    speed_score = greyguru.get('performance', {}).get('estimated_speed_score', 0)
    if speed_score > 70:
        advantages.append('Optimized for speed')
    
    return advantages

def find_opportunities(soup, raw_html: str, context: Dict) -> List[Dict]:
    """Find missed opportunities and weaknesses"""
    
    opportunities = []
    
    ninja_data = context.get('ninja', {})
    basic = context.get('basic', {})
    
    # Missing meta description
    if not basic.get('meta_description'):
        opportunities.append({
            'type': 'meta',
            'issue': 'Missing meta description',
            'impact': 'high',
            'fix': 'Add compelling meta description (150-160 chars)'
        })
    
    # Missing alt text
    images = ninja_data.get('images', {})
    alt_coverage = images.get('alt_coverage_pct', 100)
    if alt_coverage < 80:
        opportunities.append({
            'type': 'accessibility',
            'issue': f'Low alt text coverage ({alt_coverage}%)',
            'impact': 'medium',
            'fix': 'Add alt text to all images'
        })
    
    # No schema
    if not ninja_data.get('schema', {}).get('schema_types'):
        opportunities.append({
            'type': 'schema',
            'issue': 'No structured data markup',
            'impact': 'high',
            'fix': 'Add LocalBusiness or Organization schema'
        })
    
    # Thin content
    word_count = basic.get('word_count', 0)
    if word_count < 300:
        opportunities.append({
            'type': 'content',
            'issue': f'Thin content ({word_count} words)',
            'impact': 'high',
            'fix': 'Expand to at least 800 words with valuable information'
        })
    
    # Missing H1
    if basic.get('h1_count', 0) == 0:
        opportunities.append({
            'type': 'structure',
            'issue': 'No H1 heading',
            'impact': 'high',
            'fix': 'Add clear H1 with primary keyword'
        })
    
    # Multiple H1s
    if basic.get('h1_count', 0) > 1:
        opportunities.append({
            'type': 'structure',
            'issue': f"Multiple H1 tags ({basic.get('h1_count')})",
            'impact': 'low',
            'fix': 'Use only one H1 per page'
        })
    
    # No internal links
    internal_count = context.get('links', {}).get('internal_link_count', 0)
    if internal_count < 5:
        opportunities.append({
            'type': 'linking',
            'issue': 'Few internal links',
            'impact': 'medium',
            'fix': 'Add contextual internal links to related pages'
        })
    
    return opportunities
