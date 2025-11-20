#!/usr/bin/env python3
"""
SEO Unification Engine - Main Entry Point
Analyzes domains and generates comprehensive SEO reports
"""
import sys
import argparse
from pathlib import Path
from datetime import datetime

from seo_engine.core.fetcher import fetch_html, FetchError
from seo_engine.modules.analyzer import analyze_domain
from seo_engine.utils.file import save_json, save_csv
from seo_engine.utils.url import normalize_url, extract_domain
from seo_engine.utils.logger import get_logger
from seo_engine.utils.config import get_config

# Import modules to register them
import seo_engine.modules.ninja
import seo_engine.modules.greyguru
import seo_engine.modules.competitive


def analyze_single_domain(domain: str, output_dir: Path) -> dict:
    """Analyze a single domain and save results"""
    logger = get_logger()
    
    try:
        # Normalize URL
        url = normalize_url(domain)
        domain_clean = extract_domain(url)
        
        logger.info(f"Fetching {url}...")
        
        # Fetch HTML
        soup, status_code, raw_html = fetch_html(url)
        
        if status_code != 200:
            logger.warning(f"Non-200 status code: {status_code}")
        
        # Run analysis
        result = analyze_domain(domain_clean, soup, raw_html, url)
        result['fetch_status'] = status_code
        result['analyzed_at'] = datetime.now().isoformat()
        
        # Save results
        output_file = output_dir / f"{domain_clean.replace('.', '_')}.json"
        save_json(output_file, result)
        
        logger.success(f"Analysis saved to {output_file}")
        
        return result
        
    except FetchError as e:
        logger.error(f"Failed to fetch {domain}: {e}")
        return {'domain': domain, 'error': str(e), 'status': 'failed'}
    except Exception as e:
        logger.error(f"Analysis failed for {domain}: {e}")
        return {'domain': domain, 'error': str(e), 'status': 'failed'}


def main():
    parser = argparse.ArgumentParser(
        description='SEO Unification Engine - Comprehensive domain analysis'
    )
    parser.add_argument(
        'domain',
        nargs='?',
        help='Domain to analyze (e.g., example.com or https://example.com)'
    )
    parser.add_argument(
        '-o', '--output',
        default='output',
        help='Output directory (default: output)'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Verbose output'
    )
    
    args = parser.parse_args()
    
    # Setup logger
    import logging
    logger = get_logger(level=logging.DEBUG if args.verbose else logging.INFO)
    
    # Print banner
    print("=" * 60)
    print("SEO UNIFICATION ENGINE v1.0")
    print("Ninja + GreyGuru + Competitive Intelligence")
    print("=" * 60)
    print()
    
    # Check if domain provided
    if not args.domain:
        logger.error("No domain provided!")
        print("Usage: python run_unifier.py <domain>")
        print("Example: python run_unifier.py example.com")
        sys.exit(1)
    
    # Create output directory
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Analyze domain
    result = analyze_single_domain(args.domain, output_dir)
    
    # Print summary
    if result.get('status') != 'failed':
        print("\n" + "=" * 60)
        print("ANALYSIS SUMMARY")
        print("=" * 60)
        
        core = result.get('core', {})
        print(f"Domain: {result.get('domain')}")
        print(f"Title: {core.get('title', 'N/A')}")
        print(f"Word Count: {core.get('word_count', 0)}")
        print(f"H1 Count: {core.get('h1_count', 0)}")
        print(f"Internal Links: {core.get('internal_link_count', 0)}")
        print(f"External Links: {core.get('external_link_count', 0)}")
        
        # Authority scores
        authority = result.get('greyguru', {}).get('authority', {})
        if authority:
            print(f"\nEstimated Authority:")
            print(f"  Local DR: {authority.get('local_dr', 0)}")
            print(f"  Domain Authority: {authority.get('domain_authority_est', 0)}")
            print(f"  Page Authority: {authority.get('page_authority_est', 0)}")
        
        # Tech stack
        tech = result.get('greyguru', {}).get('tech_stack', {})
        if tech.get('cms'):
            print(f"\nCMS: {tech.get('cms')}")
        
        # Opportunities
        opportunities = result.get('competitive', {}).get('opportunities', [])
        if opportunities:
            print(f"\nTop Opportunities ({len(opportunities)}):")
            for opp in opportunities[:3]:
                print(f"  â€¢ {opp.get('issue')} (Impact: {opp.get('impact')})")
        
        print("\n" + "=" * 60)
    
    print()


if __name__ == "__main__":
    main()
