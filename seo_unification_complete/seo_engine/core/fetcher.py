"""
HTML fetching with retry logic and error handling
"""
import time
import requests
from bs4 import BeautifulSoup
from typing import Tuple, Optional, Dict
from ..utils.config import get_config
from ..utils.logger import get_logger

class FetchError(Exception):
    """Custom exception for fetch errors"""
    pass

def fetch_raw(url: str) -> Tuple[str, int, Dict[str, str]]:
    """
    Fetch raw HTML and headers from URL
    
    Returns:
        Tuple of (html_content, status_code, headers)
    
    Raises:
        FetchError: On fetch failure
    """
    config = get_config()
    logger = get_logger()
    
    timeout = config.get('fetch.timeout', 30)
    max_retries = config.get('fetch.max_retries', 3)
    retry_delay = config.get('fetch.retry_delay', 2)
    user_agent = config.get('fetch.user_agent')
    
    headers = {
        'User-Agent': user_agent,
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate',
        'DNT': '1',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1'
    }
    
    last_error = None
    
    for attempt in range(max_retries):
        try:
            response = requests.get(
                url,
                headers=headers,
                timeout=timeout,
                allow_redirects=True
            )
            
            # Return even on non-200 status codes
            return (
                response.text,
                response.status_code,
                dict(response.headers)
            )
            
        except requests.exceptions.Timeout as e:
            last_error = f"Timeout after {timeout}s"
            logger.warning(f"Attempt {attempt + 1}/{max_retries} failed for {url}: {last_error}")
            
        except requests.exceptions.ConnectionError as e:
            last_error = f"Connection error: {str(e)}"
            logger.warning(f"Attempt {attempt + 1}/{max_retries} failed for {url}: {last_error}")
            
        except Exception as e:
            last_error = f"Unexpected error: {str(e)}"
            logger.warning(f"Attempt {attempt + 1}/{max_retries} failed for {url}: {last_error}")
        
        # Wait before retry (except on last attempt)
        if attempt < max_retries - 1:
            time.sleep(retry_delay)
    
    # All retries failed
    raise FetchError(f"Failed to fetch {url} after {max_retries} attempts: {last_error}")

def fetch_html(url: str) -> Tuple[BeautifulSoup, int, str]:
    """
    Fetch and parse HTML from URL
    
    Returns:
        Tuple of (BeautifulSoup object, status_code, raw_html)
    
    Raises:
        FetchError: On fetch or parse failure
    """
    raw_html, status_code, headers = fetch_raw(url)
    
    try:
        soup = BeautifulSoup(raw_html, 'lxml')
        return soup, status_code, raw_html
    except Exception as e:
        raise FetchError(f"Failed to parse HTML from {url}: {str(e)}")

def is_reachable(url: str) -> bool:
    """Quick check if URL is reachable (HEAD request)"""
    config = get_config()
    user_agent = config.get('fetch.user_agent')
    
    try:
        response = requests.head(
            url,
            headers={'User-Agent': user_agent},
            timeout=10,
            allow_redirects=True
        )
        return response.status_code < 500
    except:
        return False
