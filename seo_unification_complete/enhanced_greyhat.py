"""
Enhanced Grey Hat SEO Module - OVERKILL EDITION
All the signals pro SEOs actually look at
"""
import re
import json
from typing import Dict, List
from collections import Counter
from bs4 import BeautifulSoup
import sys

sys.path.insert(0, '/mnt/project')
from seo_engine.unified.registry import register_module


@register_module(
    name='greyhat_enhanced',
    description='Enhanced grey hat SEO signals - all the data pros actually use',
    priority=45
)
def analyze(domain: str, soup: BeautifulSoup, raw_html: str, context: Dict) -> Dict:
    """Comprehensive grey hat analysis"""
    
    return {
        'indexability': analyze_indexability(soup, raw_html, context),
        'crawlability': analyze_crawlability(soup, raw_html, domain),
        'security': analyze_security(raw_html, domain),
        'link_juice': analyze_link_juice(soup, context),
        'content_depth': analyze_content_depth(soup, context),
        'social_signals': extract_social_signals(soup, raw_html),
        'reviews': analyze_reviews(soup, raw_html),
        'local_seo': analyze_local_seo(soup, context),
        'mobile': analyze_mobile_signals(soup, raw_html),
        'speed_indicators': analyze_speed_indicators(soup, raw_html),
        'ecommerce': analyze_ecommerce_signals(soup, raw_html),
        'trust_signals': analyze_trust_signals(soup, raw_html),
    }


def analyze_indexability(soup: BeautifulSoup, raw_html: str, context: Dict) -> Dict:
    """Check if page can be indexed properly"""
    
    indexability = {
        'indexable': True,
        'issues': [],
        'robots_meta': None,
        'canonical_url': None,
        'alternate_langs': [],
        'pagination_signals': {}
    }
    
    # Check robots meta
    robots_meta = soup.find('meta', attrs={'name': 'robots'})
    if robots_meta:
        content = robots_meta.get('content', '').lower()
        indexability['robots_meta'] = content
        
        if 'noindex' in content:
            indexability['indexable'] = False
            indexability['issues'].append('noindex directive found')
        
        if 'nofollow' in content:
            indexability['issues'].append('nofollow directive found')
    
    # Canonical
    canonical = soup.find('link', rel='canonical')
    if canonical:
        indexability['canonical_url'] = canonical.get('href', '')
    else:
        indexability['issues'].append('No canonical URL specified')
    
    # Alternate language versions
    for link in soup.find_all('link', rel='alternate'):
        hreflang = link.get('hreflang')
        if hreflang:
            indexability['alternate_langs'].append({
                'lang': hreflang,
                'href': link.get('href', '')
            })
    
    # Pagination
    prev_link = soup.find('link', rel='prev')
    next_link = soup.find('link', rel='next')
    if prev_link or next_link:
        indexability['pagination_signals'] = {
            'has_prev': bool(prev_link),
            'has_next': bool(next_link),
            'prev_url': prev_link.get('href', '') if prev_link else None,
            'next_url': next_link.get('href', '') if next_link else None
        }
    
    # Check for frameset (old-school issue)
    if soup.find('frameset'):
        indexability['indexable'] = False
        indexability['issues'].append('Uses framesets (not indexable)')
    
    return indexability


def analyze_crawlability(soup: BeautifulSoup, raw_html: str, domain: str) -> Dict:
    """Analyze how easily bots can crawl the site"""
    
    crawl = {
        'robots_txt_referenced': False,
        'sitemap_referenced': False,
        'javascript_links_pct': 0,
        'ajax_heavy': False,
        'render_blocking_resources': 0,
        'lazy_loading': False,
        'infinite_scroll': False
    }
    
    # Check for robots.txt references
    if 'robots.txt' in raw_html.lower():
        crawl['robots_txt_referenced'] = True
    
    # Sitemap references
    sitemap_patterns = ['sitemap.xml', 'sitemap_index.xml', 'sitemap']
    if any(pattern in raw_html.lower() for pattern in sitemap_patterns):
        crawl['sitemap_referenced'] = True
    
    # JavaScript link ratio
    all_links = soup.find_all('a', href=True)
    js_links = sum(1 for a in all_links if a.get('href', '').strip().startswith(('javascript:', '#')))
    if all_links:
        crawl['javascript_links_pct'] = round(js_links / len(all_links) * 100, 1)
    
    # AJAX detection
    ajax_indicators = ['ajax', 'xhr', 'fetch(', 'axios', '$.get', '$.post']
    if sum(raw_html.lower().count(ind) for ind in ajax_indicators) > 5:
        crawl['ajax_heavy'] = True
    
    # Render-blocking resources
    blocking_scripts = soup.find_all('script', src=True, attrs={'async': False, 'defer': False})
    blocking_styles = soup.find_all('link', rel='stylesheet')
    crawl['render_blocking_resources'] = len(blocking_scripts) + len(blocking_styles)
    
    # Lazy loading
    if 'loading="lazy"' in raw_html or 'data-src' in raw_html:
        crawl['lazy_loading'] = True
    
    # Infinite scroll
    if any(term in raw_html.lower() for term in ['infinite scroll', 'infinitescroll', 'load more']):
        crawl['infinite_scroll'] = True
    
    return crawl


def analyze_security(raw_html: str, domain: str) -> Dict:
    """Analyze security-related SEO signals"""
    
    security = {
        'https': False,
        'mixed_content_risk': False,
        'external_resources': [],
        'cdn_usage': [],
        'security_headers_referenced': False,
        'ssl_certificate_refs': 0
    }
    
    # HTTPS usage
    if 'https://' in raw_html.lower():
        security['https'] = True
    
    # Mixed content detection
    if 'http://' in raw_html and 'https://' in raw_html:
        http_count = raw_html.lower().count('http://')
        if http_count > 5:
            security['mixed_content_risk'] = True
    
    # External resources
    external_domains = set()
    for match in re.findall(r'https?://([^/"\']+)', raw_html):
        if domain not in match:
            external_domains.add(match)
    
    security['external_resources'] = list(external_domains)[:20]
    
    # CDN detection
    cdn_patterns = {
        'Cloudflare': ['cloudflare', 'cdnjs.cloudflare'],
        'CloudFront': ['cloudfront.net'],
        'Fastly': ['fastly.net'],
        'Akamai': ['akamai'],
        'BunnyCDN': ['bunny.net'],
        'KeyCDN': ['keycdn.com']
    }
    
    for cdn_name, patterns in cdn_patterns.items():
        if any(pattern in raw_html.lower() for pattern in patterns):
            security['cdn_usage'].append(cdn_name)
    
    # Security headers mentioned
    security_terms = ['hsts', 'content-security-policy', 'x-frame-options', 'x-xss-protection']
    if any(term in raw_html.lower() for term in security_terms):
        security['security_headers_referenced'] = True
    
    # SSL/TLS references
    security['ssl_certificate_refs'] = raw_html.lower().count('ssl') + raw_html.lower().count('tls')
    
    return security


def analyze_link_juice(soup: BeautifulSoup, context: Dict) -> Dict:
    """Analyze how link equity flows through the page"""
    
    juice = {
        'total_links': 0,
        'dofollow_links': 0,
        'nofollow_links': 0,
        'sponsored_links': 0,
        'ugc_links': 0,
        'internal_dofollow': 0,
        'external_dofollow': 0,
        'link_depth_score': 0,
        'orphan_page_risk': False,
        'top_ref_domains_by_authority': [],
        'top_ref_domains_by_frequency': []
    }
    
    all_links = soup.find_all('a', href=True)
    juice['total_links'] = len(all_links)
    
    internal_links = context.get('links', {}).get('internal_links', [])
    external_links = context.get('links', {}).get('external_links', [])
    
    for link in all_links:
        rel = link.get('rel', [])
        if isinstance(rel, str):
            rel = [rel]
        
        href = link.get('href', '')
        is_internal = any(href.startswith(prefix) for prefix in ['/', '#']) or context.get('domain', '') in href
        
        if 'nofollow' in rel:
            juice['nofollow_links'] += 1
        else:
            juice['dofollow_links'] += 1
            if is_internal:
                juice['internal_dofollow'] += 1
            else:
                juice['external_dofollow'] += 1
        
        if 'sponsored' in rel:
            juice['sponsored_links'] += 1
        
        if 'ugc' in rel:
            juice['ugc_links'] += 1
    
    # Link depth score (internal linking strength)
    if juice['total_links'] > 0:
        juice['link_depth_score'] = round((juice['internal_dofollow'] / juice['total_links']) * 100, 1)
    
    # Orphan page risk
    if juice['internal_dofollow'] < 3:
        juice['orphan_page_risk'] = True
    
    # Extract top ref domains by authority and frequency
    external_links = context.get('links', {}).get('external_links', [])
    
    if external_links:
        from collections import Counter
        from seo_engine.utils.url import extract_root_domain
        
        # Count links per domain
        domain_counter = Counter()
        domain_links = {}  # Track which domains link to what
        
        for link in external_links:
            try:
                root = extract_root_domain(link)
                if root:
                    domain_counter[root] += 1
                    if root not in domain_links:
                        domain_links[root] = []
                    domain_links[root].append(link)
            except:
                pass
        
        # Top 5 by frequency
        juice['top_ref_domains_by_frequency'] = [
            {
                'domain': domain,
                'link_count': count,
                'sample_links': domain_links[domain][:3]
            }
            for domain, count in domain_counter.most_common(5)
        ]
        
        # Top 5 by authority (based on TLD authority scoring)
        def get_authority_score(domain):
            """Score domains by authority signals"""
            score = 50  # Base score
            
            # TLD bonuses
            if domain.endswith('.gov'):
                score += 50
            elif domain.endswith('.edu'):
                score += 45
            elif domain.endswith('.org'):
                score += 20
            elif domain.endswith('.mil'):
                score += 40
            elif domain.endswith(('.co.uk', '.gov.uk', '.ac.uk')):
                score += 30
            
            # Known high-authority domains
            high_authority = [
                'wikipedia.org', 'github.com', 'stackoverflow.com',
                'linkedin.com', 'youtube.com', 'medium.com',
                'nytimes.com', 'bbc.co.uk', 'theguardian.com',
                'forbes.com', 'techcrunch.com', 'cnn.com',
                'nih.gov', 'cdc.gov', 'who.int'
            ]
            
            if domain in high_authority:
                score += 40
            
            # Domain age indicators (shorter often means older/established)
            domain_parts = domain.split('.')
            if len(domain_parts) == 2:  # example.com (no subdomain)
                score += 10
            
            # No hyphens often means more established
            if '-' not in domain:
                score += 5
            
            return score
        
        # Score and sort by authority
        domain_scores = []
        for domain in domain_counter.keys():
            score = get_authority_score(domain)
            domain_scores.append((domain, score, domain_counter[domain]))
        
        domain_scores.sort(key=lambda x: x[1], reverse=True)
        
        # Top 5 by authority
        juice['top_ref_domains_by_authority'] = [
            {
                'domain': domain,
                'authority_score': score,
                'link_count': count,
                'sample_links': domain_links[domain][:3]
            }
            for domain, score, count in domain_scores[:5]
        ]
    
    return juice


def analyze_content_depth(soup: BeautifulSoup, context: Dict) -> Dict:
    """Analyze content depth and structure"""
    
    depth = {
        'readability_score': 0,
        'avg_sentence_length': 0,
        'paragraph_count': 0,
        'list_count': 0,
        'table_count': 0,
        'blockquote_count': 0,
        'multimedia_count': 0,
        'heading_hierarchy_score': 100,
        'content_freshness_signals': []
    }
    
    # Paragraphs
    paragraphs = soup.find_all('p')
    depth['paragraph_count'] = len(paragraphs)
    
    # Sentence analysis
    sentences = []
    for p in paragraphs:
        text = p.get_text()
        sents = re.split(r'[.!?]+', text)
        sentences.extend([s.strip() for s in sents if s.strip()])
    
    if sentences:
        avg_words = sum(len(s.split()) for s in sentences) / len(sentences)
        depth['avg_sentence_length'] = round(avg_words, 1)
        
        # Simple readability score (lower is easier)
        if avg_words < 15:
            depth['readability_score'] = 100
        elif avg_words < 20:
            depth['readability_score'] = 75
        elif avg_words < 25:
            depth['readability_score'] = 50
        else:
            depth['readability_score'] = 25
    
    # Structural elements
    depth['list_count'] = len(soup.find_all(['ul', 'ol']))
    depth['table_count'] = len(soup.find_all('table'))
    depth['blockquote_count'] = len(soup.find_all('blockquote'))
    
    # Multimedia
    depth['multimedia_count'] = len(soup.find_all(['img', 'video', 'audio', 'iframe']))
    
    # Heading hierarchy check
    headings = context.get('headings', {})
    h1_count = len(headings.get('h1', []))
    
    if h1_count == 0:
        depth['heading_hierarchy_score'] -= 30
    elif h1_count > 1:
        depth['heading_hierarchy_score'] -= 15
    
    # Check for proper nesting
    all_headings = []
    for i in range(1, 7):
        for h in soup.find_all(f'h{i}'):
            all_headings.append((i, h.get_text(strip=True)))
    
    # Simple check: H2 should come after H1, H3 after H2, etc.
    if all_headings:
        last_level = 0
        for level, text in all_headings:
            if level > last_level + 1:
                depth['heading_hierarchy_score'] -= 10
            last_level = level
    
    # Content freshness signals
    freshness_terms = ['updated', 'published', 'modified', 'posted', 'last edited', str(2024), str(2025)]
    text = soup.get_text().lower()
    for term in freshness_terms:
        if term in text:
            depth['content_freshness_signals'].append(term)
    
    return depth


def extract_social_signals(soup: BeautifulSoup, raw_html: str) -> Dict:
    """Extract social media and sharing signals"""
    
    social = {
        'social_share_buttons': [],
        'social_profile_links': [],
        'og_complete': False,
        'twitter_card_complete': False,
        'social_meta_score': 0
    }
    
    # Share button detection
    share_patterns = [
        'facebook.com/sharer',
        'twitter.com/share',
        'twitter.com/intent/tweet',
        'linkedin.com/share',
        'pinterest.com/pin',
        'reddit.com/submit',
        'wa.me',  # WhatsApp
        'addthis',
        'sharethis'
    ]
    
    for pattern in share_patterns:
        if pattern in raw_html.lower():
            social['social_share_buttons'].append(pattern.split('.')[0].split('/')[0])
    
    # Social profile links
    social_domains = ['facebook.com', 'twitter.com', 'instagram.com', 'linkedin.com', 'youtube.com', 'tiktok.com']
    for link in soup.find_all('a', href=True):
        href = link.get('href', '').lower()
        for domain in social_domains:
            if domain in href and 'share' not in href:
                social['social_profile_links'].append(domain.split('.')[0])
    
    social['social_profile_links'] = list(set(social['social_profile_links']))
    
    # OG tags completeness
    og_tags = soup.find_all('meta', property=lambda x: x and x.startswith('og:'))
    required_og = ['og:title', 'og:description', 'og:image', 'og:url']
    found_og = [tag.get('property') for tag in og_tags]
    
    if all(req in found_og for req in required_og):
        social['og_complete'] = True
        social['social_meta_score'] += 50
    
    # Twitter Card
    twitter_tags = soup.find_all('meta', attrs={'name': lambda x: x and x.startswith('twitter:')})
    required_twitter = ['twitter:card', 'twitter:title', 'twitter:description']
    found_twitter = [tag.get('name') for tag in twitter_tags]
    
    if all(req in found_twitter for req in required_twitter):
        social['twitter_card_complete'] = True
        social['social_meta_score'] += 50
    
    return social


def analyze_reviews(soup: BeautifulSoup, raw_html: str) -> Dict:
    """Analyze review and rating signals"""
    
    reviews = {
        'schema_ratings': {},
        'onpage_ratings': [],
        'review_sections': 0,
        'testimonials': 0,
        'star_count': 0,
        'review_platform_links': []
    }
    
    # Schema.org ratings
    for script in soup.find_all('script', type='application/ld+json'):
        try:
            data = json.loads(script.string)
            if isinstance(data, dict):
                rating = data.get('aggregateRating', {})
                if rating:
                    reviews['schema_ratings'] = {
                        'rating_value': rating.get('ratingValue'),
                        'review_count': rating.get('reviewCount'),
                        'best_rating': rating.get('bestRating', 5),
                        'worst_rating': rating.get('worstRating', 1)
                    }
        except:
            pass
    
    # On-page rating numbers
    rating_patterns = [
        r'(\d+\.?\d*)\s*out of\s*5',
        r'(\d+\.?\d*)\s*stars?',
        r'rated\s*(\d+\.?\d*)',
        r'score[:\s]*(\d+\.?\d*)'
    ]
    
    text = soup.get_text()
    for pattern in rating_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        for match in matches:
            try:
                rating = float(match)
                if 0 <= rating <= 5:
                    reviews['onpage_ratings'].append(rating)
            except:
                pass
    
    # Star symbols
    reviews['star_count'] = text.count('★') + text.count('⭐')
    
    # Review sections
    review_keywords = ['review', 'testimonial', 'feedback', 'customer says', 'client says']
    for keyword in review_keywords:
        if keyword in text.lower():
            reviews['review_sections'] += text.lower().count(keyword)
    
    # Testimonials
    reviews['testimonials'] = len(soup.find_all(class_=lambda x: x and 'testimonial' in x.lower()))
    reviews['testimonials'] += len(soup.find_all(id=lambda x: x and 'testimonial' in x.lower()))
    
    # Review platform links
    platforms = ['google.com/maps', 'yelp.com', 'trustpilot', 'reviews', 'g.page']
    for link in soup.find_all('a', href=True):
        href = link.get('href', '').lower()
        for platform in platforms:
            if platform in href:
                reviews['review_platform_links'].append(platform)
    
    return reviews


def analyze_local_seo(soup: BeautifulSoup, context: Dict) -> Dict:
    """Analyze local SEO signals"""
    
    local = {
        'nap_complete': False,
        'hours_listed': False,
        'local_schema': False,
        'map_embedded': False,
        'location_keywords': [],
        'service_area_mentioned': False,
        'google_maps_link': False
    }
    
    # NAP completeness
    ninja_data = context.get('ninja', {})
    nap = ninja_data.get('nap', {})
    
    if nap.get('phones') and nap.get('emails') and nap.get('addresses'):
        local['nap_complete'] = True
    
    # Business hours
    text = soup.get_text().lower()
    hours_patterns = ['monday', 'tuesday', 'wednesday', 'hours', 'open', 'closed', 'am', 'pm']
    if sum(text.count(p) for p in hours_patterns) > 5:
        local['hours_listed'] = True
    
    # Local business schema
    schema_types = ninja_data.get('schema', {}).get('schema_types', [])
    if any(s in ['LocalBusiness', 'Restaurant', 'Store', 'Organization'] for s in schema_types):
        local['local_schema'] = True
    
    # Map embed
    if 'google.com/maps/embed' in soup.get_text() or soup.find('iframe', src=lambda x: x and 'maps' in x):
        local['map_embedded'] = True
    
    # Location keywords in content
    # Common city/state patterns
    location_patterns = [
        r'\b\w+,\s*[A-Z]{2}\b',  # City, ST
        r'\b\w+\s+\w+,\s*[A-Z]{2}\b',  # City Name, ST
    ]
    
    for pattern in location_patterns:
        matches = re.findall(pattern, soup.get_text())
        local['location_keywords'].extend(matches[:10])
    
    # Service area
    if any(term in text for term in ['serving', 'service area', 'we serve', 'serving areas']):
        local['service_area_mentioned'] = True
    
    # Google Maps link
    for link in soup.find_all('a', href=True):
        if 'google.com/maps' in link.get('href', ''):
            local['google_maps_link'] = True
            break
    
    return local


def analyze_mobile_signals(soup: BeautifulSoup, raw_html: str) -> Dict:
    """Analyze mobile optimization signals"""
    
    mobile = {
        'viewport_meta': False,
        'responsive_images': 0,
        'mobile_friendly_score': 0,
        'touch_icons': 0,
        'amp_version': False,
        'mobile_menu_detected': False
    }
    
    # Viewport meta
    viewport = soup.find('meta', attrs={'name': 'viewport'})
    if viewport:
        mobile['viewport_meta'] = True
        mobile['mobile_friendly_score'] += 30
    
    # Responsive images
    responsive_imgs = soup.find_all('img', attrs={'srcset': True})
    mobile['responsive_images'] = len(responsive_imgs)
    if responsive_imgs:
        mobile['mobile_friendly_score'] += 20
    
    # Touch icons
    touch_icons = soup.find_all('link', rel=lambda x: x and 'icon' in x.lower())
    mobile['touch_icons'] = len(touch_icons)
    if touch_icons:
        mobile['mobile_friendly_score'] += 10
    
    # AMP
    if 'ampproject.org' in raw_html or soup.find('html', attrs={'amp': True}):
        mobile['amp_version'] = True
        mobile['mobile_friendly_score'] += 20
    
    # Mobile menu
    mobile_menu_patterns = ['mobile-menu', 'hamburger', 'menu-toggle', 'nav-toggle']
    if any(pattern in raw_html.lower() for pattern in mobile_menu_patterns):
        mobile['mobile_menu_detected'] = True
        mobile['mobile_friendly_score'] += 20
    
    mobile['mobile_friendly_score'] = min(100, mobile['mobile_friendly_score'])
    
    return mobile


def analyze_speed_indicators(soup: BeautifulSoup, raw_html: str) -> Dict:
    """Analyze page speed optimization indicators"""
    
    speed = {
        'async_scripts': 0,
        'defer_scripts': 0,
        'preload_links': 0,
        'prefetch_links': 0,
        'dns_prefetch': 0,
        'lazy_load_images': 0,
        'minified_likely': False,
        'compression_likely': False,
        'critical_css_inline': False
    }
    
    # Async/defer scripts
    scripts = soup.find_all('script', src=True)
    for script in scripts:
        if script.get('async'):
            speed['async_scripts'] += 1
        if script.get('defer'):
            speed['defer_scripts'] += 1
    
    # Preload/prefetch
    for link in soup.find_all('link'):
        rel = link.get('rel', [])
        if isinstance(rel, str):
            rel = [rel]
        
        if 'preload' in rel:
            speed['preload_links'] += 1
        if 'prefetch' in rel:
            speed['prefetch_links'] += 1
        if 'dns-prefetch' in rel:
            speed['dns_prefetch'] += 1
    
    # Lazy loading
    speed['lazy_load_images'] = len(soup.find_all('img', loading='lazy'))
    
    # Minification check (rough heuristic)
    if len(raw_html) < 50000 and raw_html.count('\n') < 100:
        speed['minified_likely'] = True
    
    # Check for inline critical CSS
    style_tags = soup.find_all('style')
    if style_tags and len(str(style_tags[0])) > 500:
        speed['critical_css_inline'] = True
    
    return speed


def analyze_ecommerce_signals(soup: BeautifulSoup, raw_html: str) -> Dict:
    """Analyze e-commerce specific signals"""
    
    ecom = {
        'is_ecommerce': False,
        'product_schema': False,
        'add_to_cart_buttons': 0,
        'price_found': False,
        'currency_detected': [],
        'checkout_detected': False,
        'payment_methods': [],
        'shipping_info': False,
        'return_policy': False
    }
    
    # E-commerce indicators
    ecom_patterns = ['add to cart', 'buy now', 'shop now', 'add to bag', 'purchase']
    text = soup.get_text().lower()
    
    for pattern in ecom_patterns:
        if pattern in text:
            ecom['is_ecommerce'] = True
            break
    
    # Add to cart buttons
    for button in soup.find_all(['button', 'a', 'input']):
        btn_text = button.get_text().lower()
        if any(p in btn_text for p in ['add to cart', 'add to bag', 'buy']):
            ecom['add_to_cart_buttons'] += 1
    
    # Product schema
    for script in soup.find_all('script', type='application/ld+json'):
        try:
            data = json.loads(script.string)
            if isinstance(data, dict) and data.get('@type') in ['Product', 'Offer']:
                ecom['product_schema'] = True
        except:
            pass
    
    # Price detection
    price_patterns = [r'\$\d+', r'£\d+', r'€\d+', r'¥\d+', r'\d+\.\d{2}']
    for pattern in price_patterns:
        if re.search(pattern, text):
            ecom['price_found'] = True
            break
    
    # Currency
    currencies = {'$': 'USD', '£': 'GBP', '€': 'EUR', '¥': 'JPY'}
    for symbol, code in currencies.items():
        if symbol in text:
            ecom['currency_detected'].append(code)
    
    # Checkout
    if 'checkout' in text or 'cart' in text:
        ecom['checkout_detected'] = True
    
    # Payment methods
    payment_keywords = ['paypal', 'stripe', 'visa', 'mastercard', 'amex', 'apple pay', 'google pay']
    for keyword in payment_keywords:
        if keyword in text:
            ecom['payment_methods'].append(keyword)
    
    # Policies
    if 'shipping' in text or 'delivery' in text:
        ecom['shipping_info'] = True
    if 'return' in text or 'refund' in text:
        ecom['return_policy'] = True
    
    return ecom


def analyze_trust_signals(soup: BeautifulSoup, raw_html: str) -> Dict:
    """Analyze trust and credibility signals"""
    
    trust = {
        'ssl_badge': False,
        'trust_badges': [],
        'certifications': [],
        'awards_mentioned': False,
        'years_in_business': None,
        'team_page': False,
        'about_page': False,
        'privacy_policy': False,
        'terms_of_service': False,
        'contact_page': False,
        'physical_address': False,
        'business_registration': False
    }
    
    text = soup.get_text().lower()
    
    # SSL/security badges
    security_terms = ['secure', 'ssl', 'encrypted', 'protected', 'verified']
    if any(term in text for term in security_terms):
        trust['ssl_badge'] = True
    
    # Trust badges
    trust_badge_terms = ['bbb', 'better business bureau', 'trustpilot', 'verified', 'certified', 'accredited']
    for term in trust_badge_terms:
        if term in text:
            trust['trust_badges'].append(term)
    
    # Certifications
    cert_patterns = ['iso', 'certified', 'accredited', 'licensed', 'registered']
    for pattern in cert_patterns:
        if pattern in text:
            trust['certifications'].append(pattern)
    
    # Awards
    if 'award' in text or 'winner' in text or 'recognized' in text:
        trust['awards_mentioned'] = True
    
    # Years in business
    year_match = re.search(r'since\s+(\d{4})', text)
    if year_match:
        trust['years_in_business'] = 2024 - int(year_match.group(1))
    
    # Important pages
    for link in soup.find_all('a', href=True):
        href = link.get('href', '').lower()
        link_text = link.get_text().lower()
        
        if 'team' in href or 'about' in link_text:
            trust['team_page'] = True
        if 'about' in href:
            trust['about_page'] = True
        if 'privacy' in href:
            trust['privacy_policy'] = True
        if 'terms' in href or 'tos' in href:
            trust['terms_of_service'] = True
        if 'contact' in href:
            trust['contact_page'] = True
    
    # Physical address (pattern matching)
    address_pattern = r'\d+\s+\w+\s+(street|st|avenue|ave|road|rd|drive|dr|boulevard|blvd)'
    if re.search(address_pattern, text, re.IGNORECASE):
        trust['physical_address'] = True
    
    # Business registration numbers
    registration_patterns = ['ein', 'tax id', 'registration number', 'company number']
    if any(pattern in text for pattern in registration_patterns):
        trust['business_registration'] = True
    
    return trust
