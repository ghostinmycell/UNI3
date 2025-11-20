"""
HTML parsing and basic metric extraction
"""
import re
from bs4 import BeautifulSoup
from typing import Dict, List, Tuple
from collections import Counter
from ..utils.url import is_internal_link, make_absolute, extract_domain

def extract_basic(soup: BeautifulSoup) -> Dict:
    """Extract basic page metrics"""
    
    # Title
    title_tag = soup.find('title')
    title = title_tag.get_text(strip=True) if title_tag else ""
    
    # Meta description
    meta_desc = ""
    meta_tag = soup.find('meta', attrs={'name': 'description'})
    if meta_tag:
        meta_desc = meta_tag.get('content', '').strip()
    
    # Heading counts
    h1_count = len(soup.find_all('h1'))
    h2_count = len(soup.find_all('h2'))
    h3_count = len(soup.find_all('h3'))
    h4_count = len(soup.find_all('h4'))
    h5_count = len(soup.find_all('h5'))
    h6_count = len(soup.find_all('h6'))
    
    # Word count (visible text only)
    word_count = count_words(soup)
    
    return {
        'title': title,
        'title_length': len(title),
        'meta_description': meta_desc,
        'meta_description_length': len(meta_desc),
        'h1_count': h1_count,
        'h2_count': h2_count,
        'h3_count': h3_count,
        'h4_count': h4_count,
        'h5_count': h5_count,
        'h6_count': h6_count,
        'word_count': word_count
    }

def extract_headings(soup: BeautifulSoup) -> Dict[str, List[str]]:
    """Extract all heading text"""
    headings = {}
    
    for level in range(1, 7):
        tag = f'h{level}'
        headings[tag] = [
            h.get_text(strip=True) 
            for h in soup.find_all(tag)
        ]
    
    return headings

def extract_links(soup: BeautifulSoup, base_url: str, domain: str) -> Dict:
    """Extract and categorize links"""
    internal_links = []
    external_links = []
    anchor_texts = []
    
    for link in soup.find_all('a', href=True):
        href = link.get('href', '').strip()
        
        if not href or href.startswith(('#', 'javascript:', 'mailto:', 'tel:')):
            continue
        
        # Make absolute
        absolute_url = make_absolute(href, base_url)
        
        # Get anchor text
        anchor = link.get_text(strip=True)
        if anchor:
            anchor_texts.append(anchor)
        
        # Categorize
        if is_internal_link(absolute_url, domain):
            internal_links.append(absolute_url)
        else:
            external_links.append(absolute_url)
    
    # Calculate anchor diversity (unique anchors / total anchors)
    anchor_diversity = 0.0
    if anchor_texts:
        unique_anchors = len(set(anchor_texts))
        anchor_diversity = unique_anchors / len(anchor_texts)
    
    return {
        'internal_links': internal_links,
        'external_links': external_links,
        'anchor_texts': anchor_texts,
        'internal_link_count': len(internal_links),
        'external_link_count': len(external_links),
        'total_link_count': len(internal_links) + len(external_links),
        'anchor_diversity': round(anchor_diversity, 3)
    }

def extract_images(soup: BeautifulSoup, base_url: str) -> List[Dict]:
    """Extract image information"""
    images = []
    
    for img in soup.find_all('img'):
        src = img.get('src', '').strip()
        if not src:
            continue
        
        images.append({
            'src': make_absolute(src, base_url),
            'alt': img.get('alt', '').strip(),
            'title': img.get('title', '').strip(),
            'has_alt': bool(img.get('alt', '').strip())
        })
    
    return images

def count_words(soup: BeautifulSoup) -> int:
    """Count words in visible text"""
    # Remove script and style elements
    for script in soup(['script', 'style', 'meta', 'link']):
        script.decompose()
    
    # Get text
    text = soup.get_text()
    
    # Count words
    words = re.findall(r'\b\w+\b', text)
    return len(words)

def extract_meta_tags(soup: BeautifulSoup) -> Dict[str, str]:
    """Extract all meta tags"""
    meta_tags = {}
    
    for meta in soup.find_all('meta'):
        # Try name attribute
        name = meta.get('name') or meta.get('property')
        content = meta.get('content')
        
        if name and content:
            meta_tags[name.lower()] = content.strip()
    
    return meta_tags

def extract_top_keywords(soup: BeautifulSoup, top_n: int = 20) -> List[Tuple[str, int]]:
    """Extract most common keywords from visible text"""
    # Remove script and style elements
    for script in soup(['script', 'style', 'meta', 'link']):
        script.decompose()
    
    # Get text and lowercase
    text = soup.get_text().lower()
    
    # Extract words (3+ characters)
    words = re.findall(r'\b\w{3,}\b', text)
    
    # Common stopwords to filter
    stopwords = {
        'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 'can', 'her', 
        'was', 'one', 'our', 'out', 'this', 'that', 'with', 'have', 'from',
        'they', 'been', 'will', 'what', 'your', 'about', 'which', 'when',
        'make', 'like', 'time', 'just', 'know', 'take', 'into', 'year'
    }
    
    # Filter stopwords and count
    filtered_words = [w for w in words if w not in stopwords]
    counter = Counter(filtered_words)
    
    return counter.most_common(top_n)
