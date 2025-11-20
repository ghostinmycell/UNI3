"""
SEO Ninja v1 - Comprehensive HTML analysis
Restored original behavior: deep meta, schema, NAP, keyword analysis
"""
import re
import json
from bs4 import BeautifulSoup
from typing import Dict, List, Any
from collections import Counter
from ..unified.registry import register_module

@register_module(
    name='ninja',
    description='SEO Ninja v1 - Deep meta, schema, NAP, and keyword analysis',
    priority=20
)
def analyze(domain: str, soup: BeautifulSoup, raw_html: str, context: Dict) -> Dict[str, Any]:
    """Run complete SEO Ninja v1 analysis"""
    
    return {
        'meta': extract_meta(soup),
        'schema': extract_schema(soup, raw_html),
        'social': extract_social(soup),
        'images': extract_images_detailed(soup, context.get('base_url', '')),
        'nap': extract_nap(soup, raw_html),
        'keywords': extract_keywords_detailed(soup),
        'content_metrics': analyze_content_metrics(soup, raw_html),
        'tech_signals': extract_tech_signals(soup, raw_html),
        'spam_signals': detect_spam_signals(soup, raw_html)
    }

def extract_meta(soup: BeautifulSoup) -> Dict:
    """Extract all meta tags and SEO-critical tags"""
    meta = {}
    
    # Title
    title_tag = soup.find('title')
    meta['title'] = title_tag.get_text(strip=True) if title_tag else ""
    meta['title_length'] = len(meta['title'])
    
    # Canonical
    canonical = soup.find('link', rel='canonical')
    meta['canonical'] = canonical.get('href', '') if canonical else ""
    
    # All meta tags
    meta_tags = {}
    for tag in soup.find_all('meta'):
        name = tag.get('name') or tag.get('property') or tag.get('http-equiv')
        content = tag.get('content', '')
        
        if name:
            meta_tags[name.lower()] = content
    
    meta['meta_tags'] = meta_tags
    
    # Key SEO meta
    meta['description'] = meta_tags.get('description', '')
    meta['description_length'] = len(meta['description'])
    meta['keywords'] = meta_tags.get('keywords', '')
    meta['robots'] = meta_tags.get('robots', '')
    meta['viewport'] = meta_tags.get('viewport', '')
    
    # Verification tags
    meta['google_site_verification'] = meta_tags.get('google-site-verification', '')
    meta['msvalidate'] = meta_tags.get('msvalidate.01', '')
    
    return meta

def extract_schema(soup: BeautifulSoup, raw_html: str) -> Dict:
    """Extract JSON-LD schema and microdata"""
    schema_data = {
        'jsonld_blocks': [],
        'microdata_items': [],
        'schema_types': set()
    }
    
    # Extract JSON-LD
    for script in soup.find_all('script', type='application/ld+json'):
        try:
            data = json.loads(script.string)
            schema_data['jsonld_blocks'].append(data)
            
            # Extract types
            if isinstance(data, dict):
                schema_type = data.get('@type')
                if schema_type:
                    if isinstance(schema_type, list):
                        schema_data['schema_types'].update(schema_type)
                    else:
                        schema_data['schema_types'].add(schema_type)
        except:
            pass
    
    # Extract microdata (basic)
    for item in soup.find_all(attrs={'itemscope': True}):
        item_type = item.get('itemtype', '')
        item_data = {
            'type': item_type,
            'properties': {}
        }
        
        for prop in item.find_all(attrs={'itemprop': True}):
            prop_name = prop.get('itemprop')
            prop_value = prop.get('content') or prop.get_text(strip=True)
            item_data['properties'][prop_name] = prop_value
        
        schema_data['microdata_items'].append(item_data)
        
        # Extract type
        if item_type:
            type_name = item_type.split('/')[-1]
            schema_data['schema_types'].add(type_name)
    
    schema_data['schema_types'] = list(schema_data['schema_types'])
    
    return schema_data

def extract_social(soup: BeautifulSoup) -> Dict:
    """Extract Open Graph and Twitter Card data"""
    social = {
        'og': {},
        'twitter': {}
    }
    
    for meta in soup.find_all('meta'):
        prop = meta.get('property', '')
        name = meta.get('name', '')
        content = meta.get('content', '')
        
        if prop.startswith('og:'):
            social['og'][prop] = content
        elif name.startswith('twitter:'):
            social['twitter'][name] = content
    
    return social

def extract_images_detailed(soup: BeautifulSoup, base_url: str) -> Dict:
    """Extract detailed image information"""
    images = []
    
    for img in soup.find_all('img'):
        src = img.get('src', '')
        if not src:
            continue
        
        images.append({
            'src': src,
            'alt': img.get('alt', ''),
            'title': img.get('title', ''),
            'width': img.get('width', ''),
            'height': img.get('height', ''),
            'loading': img.get('loading', ''),
            'has_alt': bool(img.get('alt', '').strip()),
            'has_dimensions': bool(img.get('width') or img.get('height'))
        })
    
    # Calculate stats
    total_images = len(images)
    images_with_alt = sum(1 for img in images if img['has_alt'])
    alt_coverage = (images_with_alt / total_images * 100) if total_images > 0 else 0
    
    return {
        'images': images,
        'total_count': total_images,
        'with_alt_count': images_with_alt,
        'alt_coverage_pct': round(alt_coverage, 1)
    }

def extract_nap(soup: BeautifulSoup, raw_html: str) -> Dict:
    """Extract Name, Address, Phone (NAP) information"""
    nap = {
        'phones': [],
        'emails': [],
        'addresses': []
    }
    
    # Phone regex (various formats)
    phone_patterns = [
        r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',
        r'\+1[-.\s]?\d{3}[-.\s]?\d{3}[-.\s]?\d{4}',
        r'\d{3}[-.\s]?\d{4}'  # 7-digit
    ]
    
    text = soup.get_text()
    
    for pattern in phone_patterns:
        phones = re.findall(pattern, text)
        nap['phones'].extend(phones)
    
    # Deduplicate and clean
    nap['phones'] = list(set(p.strip() for p in nap['phones'] if p.strip()))
    
    # Email regex
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    emails = re.findall(email_pattern, text)
    nap['emails'] = list(set(emails))
    
    # Try to find address in schema
    for script in soup.find_all('script', type='application/ld+json'):
        try:
            data = json.loads(script.string)
            if isinstance(data, dict):
                address = data.get('address', {})
                if isinstance(address, dict):
                    street = address.get('streetAddress', '')
                    city = address.get('addressLocality', '')
                    state = address.get('addressRegion', '')
                    zip_code = address.get('postalCode', '')
                    
                    if any([street, city, state, zip_code]):
                        full_address = f"{street}, {city}, {state} {zip_code}".strip(', ')
                        nap['addresses'].append(full_address)
        except:
            pass
    
    return nap

def extract_keywords_detailed(soup: BeautifulSoup) -> List[Dict]:
    """Extract keyword frequency and prominence"""
    # Remove non-content
    for tag in soup(['script', 'style', 'meta', 'link']):
        tag.decompose()
    
    text = soup.get_text().lower()
    words = re.findall(r'\b\w{3,}\b', text)
    
    # Stopwords
    stopwords = {
        'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 'can', 'her',
        'was', 'one', 'our', 'out', 'this', 'that', 'with', 'have', 'from',
        'they', 'been', 'will', 'what', 'your', 'about', 'which', 'when',
        'make', 'like', 'time', 'just', 'know', 'take', 'into', 'year',
        'than', 'them', 'some', 'these', 'would', 'other', 'there', 'more'
    }
    
    filtered = [w for w in words if w not in stopwords]
    counter = Counter(filtered)
    
    keywords = []
    for word, count in counter.most_common(50):
        keywords.append({
            'keyword': word,
            'count': count,
            'density_pct': round(count / len(filtered) * 100, 2) if filtered else 0
        })
    
    return keywords

def analyze_content_metrics(soup: BeautifulSoup, raw_html: str) -> Dict:
    """Analyze content quality metrics"""
    # Content vs code ratio
    content_length = len(soup.get_text())
    code_length = len(raw_html)
    content_to_code_ratio = (content_length / code_length) if code_length > 0 else 0
    
    # Paragraph count
    paragraphs = soup.find_all('p')
    paragraph_count = len(paragraphs)
    avg_paragraph_length = sum(len(p.get_text()) for p in paragraphs) / paragraph_count if paragraph_count > 0 else 0
    
    # Thin content check
    thin_score = 0.0
    if content_length < 300:
        thin_score = 1.0
    elif content_length < 600:
        thin_score = 0.5
    
    return {
        'content_to_code_ratio': round(content_to_code_ratio, 3),
        'paragraph_count': paragraph_count,
        'avg_paragraph_length': round(avg_paragraph_length, 1),
        'thin_content_score': thin_score
    }

def extract_tech_signals(soup: BeautifulSoup, raw_html: str) -> Dict:
    """Detect technology signals"""
    tech = {
        'cms': None,
        'frameworks': [],
        'analytics': [],
        'tag_managers': []
    }
    
    # CMS detection
    if 'wp-content' in raw_html or 'wordpress' in raw_html.lower():
        tech['cms'] = 'WordPress'
    elif 'shopify' in raw_html.lower():
        tech['cms'] = 'Shopify'
    elif 'wix.com' in raw_html:
        tech['cms'] = 'Wix'
    elif 'squarespace' in raw_html.lower():
        tech['cms'] = 'Squarespace'
    
    # Generator meta tag
    generator = soup.find('meta', attrs={'name': 'generator'})
    if generator:
        content = generator.get('content', '')
        if content and not tech['cms']:
            tech['cms'] = content.split()[0] if content else None
    
    # Analytics
    if 'google-analytics' in raw_html or 'gtag' in raw_html:
        tech['analytics'].append('Google Analytics')
    if 'fbq' in raw_html:
        tech['analytics'].append('Facebook Pixel')
    
    # Tag managers
    if 'googletagmanager' in raw_html:
        tech['tag_managers'].append('Google Tag Manager')
    
    # Frameworks
    if 'react' in raw_html.lower():
        tech['frameworks'].append('React')
    if 'vue' in raw_html.lower():
        tech['frameworks'].append('Vue')
    if 'angular' in raw_html.lower():
        tech['frameworks'].append('Angular')
    if 'jquery' in raw_html.lower():
        tech['frameworks'].append('jQuery')
    
    return tech

def detect_spam_signals(soup: BeautifulSoup, raw_html: str) -> Dict:
    """Detect potential spam signals"""
    signals = {
        'spam_score': 0.0,
        'hidden_text': False,
        'keyword_stuffing': False,
        'suspicious_links': 0
    }
    
    # Hidden text detection
    for tag in soup.find_all(style=True):
        style = tag.get('style', '').lower()
        if any(x in style for x in ['display:none', 'visibility:hidden', 'font-size:0']):
            signals['hidden_text'] = True
            signals['spam_score'] += 0.3
    
    # Keyword stuffing check (very basic)
    text = soup.get_text().lower()
    words = re.findall(r'\b\w+\b', text)
    if words:
        counter = Counter(words)
        most_common = counter.most_common(1)[0]
        if most_common[1] / len(words) > 0.05:  # More than 5% single word
            signals['keyword_stuffing'] = True
            signals['spam_score'] += 0.3
    
    # Suspicious links (basic check)
    for link in soup.find_all('a', href=True):
        href = link.get('href', '').lower()
        if any(x in href for x in ['casino', 'poker', 'viagra', 'cialis']):
            signals['suspicious_links'] += 1
    
    if signals['suspicious_links'] > 0:
        signals['spam_score'] += 0.2
    
    signals['spam_score'] = min(1.0, signals['spam_score'])
    
    return signals
