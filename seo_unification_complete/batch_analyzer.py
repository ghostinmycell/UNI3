#!/usr/bin/env python3
"""
SEO Unification Engine - BATCH PROCESSOR
Enhanced with grey hat signals + CSV export
"""
import sys
import csv
import json
import time
from pathlib import Path
from datetime import datetime
from typing import List, Dict

# Add the project to path
sys.path.insert(0, '/mnt/project')

from seo_engine.core.fetcher import fetch_html, FetchError
from seo_engine.modules.analyzer import analyze_domain
from seo_engine.utils.logger import get_logger
from seo_engine.utils.url import normalize_url, extract_domain

# Import modules to register them
import seo_engine.modules.ninja
import seo_engine.modules.greyguru
import seo_engine.modules.competitive


def load_domains(file_path: str) -> List[str]:
    """Load domains from text file"""
    domains = []
    try:
        with open(file_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    domains.append(line.split()[0])  # Take first word, ignore comments
    except FileNotFoundError:
        print(f"❌ File not found: {file_path}")
        return []
    
    return domains


def flatten_for_csv(result: Dict, domain: str) -> Dict:
    """Flatten nested JSON into CSV-friendly format"""
    flat = {'domain': domain}
    
    # Core metrics
    core = result.get('core', {})
    flat['status'] = 'success' if result.get('fetch_status') == 200 else 'failed'
    flat['title'] = core.get('title', '')
    flat['title_length'] = core.get('title_length', 0)
    flat['meta_description'] = core.get('meta_description', '')
    flat['meta_desc_length'] = core.get('meta_description_length', 0)
    flat['word_count'] = core.get('word_count', 0)
    flat['h1_count'] = core.get('h1_count', 0)
    flat['h2_count'] = core.get('h2_count', 0)
    flat['h3_count'] = core.get('h3_count', 0)
    flat['internal_links'] = core.get('internal_link_count', 0)
    flat['external_links'] = core.get('external_link_count', 0)
    flat['images_count'] = core.get('images_count', 0)
    
    # Ninja data
    ninja = result.get('ninja', {})
    
    # Schema
    schema = ninja.get('schema', {})
    flat['schema_types'] = ', '.join(schema.get('schema_types', []))
    flat['schema_count'] = len(schema.get('jsonld_blocks', []))
    
    # NAP
    nap = ninja.get('nap', {})
    flat['phones'] = ', '.join(nap.get('phones', []))
    flat['emails'] = ', '.join(nap.get('emails', []))
    flat['addresses'] = ', '.join(nap.get('addresses', []))
    
    # Images
    images = ninja.get('images', {})
    flat['alt_coverage_pct'] = images.get('alt_coverage_pct', 0)
    
    # Content metrics
    content = ninja.get('content_metrics', {})
    flat['content_to_code_ratio'] = content.get('content_to_code_ratio', 0)
    flat['thin_content_score'] = content.get('thin_content_score', 0)
    
    # Spam signals
    spam = ninja.get('spam_signals', {})
    flat['spam_score'] = spam.get('spam_score', 0)
    flat['hidden_text'] = spam.get('hidden_text', False)
    flat['keyword_stuffing'] = spam.get('keyword_stuffing', False)
    
    # GreyGuru authority
    greyguru = result.get('greyguru', {})
    authority = greyguru.get('authority', {})
    flat['local_dr'] = authority.get('local_dr', 0)
    flat['domain_authority'] = authority.get('domain_authority_est', 0)
    flat['page_authority'] = authority.get('page_authority_est', 0)
    flat['trust_flow'] = authority.get('trust_flow_est', 0)
    flat['citation_flow'] = authority.get('citation_flow_est', 0)
    
    # Tech stack
    tech = greyguru.get('tech_stack', {})
    flat['cms'] = tech.get('cms', '')
    flat['frameworks'] = ', '.join(tech.get('frameworks', []))
    flat['analytics'] = ', '.join(tech.get('analytics', []))
    flat['cdn'] = ', '.join(tech.get('cdn', []))
    
    # Performance
    perf = greyguru.get('performance', {})
    flat['html_size_kb'] = perf.get('html_size_kb', 0)
    flat['speed_score'] = perf.get('estimated_speed_score', 0)
    
    # Backlinks
    backlinks = greyguru.get('backlinks', {})
    flat['ref_domains'] = backlinks.get('total_ref_domains', 0)
    flat['gov_links'] = backlinks.get('authority_tlds', {}).get('gov', 0)
    flat['edu_links'] = backlinks.get('authority_tlds', {}).get('edu', 0)
    
    # Competitive
    competitive = result.get('competitive', {})
    
    # Content strategy
    strategy = competitive.get('content_strategy', {})
    flat['content_depth'] = strategy.get('content_depth', '')
    flat['content_type'] = strategy.get('content_type', '')
    
    # Conversion elements
    conversion = competitive.get('conversion_elements', {})
    flat['forms_count'] = conversion.get('forms', 0)
    flat['ctas_count'] = len(conversion.get('ctas', []))
    flat['phone_links'] = conversion.get('phone_links', 0)
    flat['booking_widgets'] = conversion.get('booking_widgets', False)
    
    # Opportunities
    opportunities = competitive.get('opportunities', [])
    flat['opportunities_count'] = len(opportunities)
    flat['high_impact_issues'] = len([o for o in opportunities if o.get('impact') == 'high'])
    
    # Top keywords
    keywords = core.get('top_keywords', [])[:5]
    for i, kw in enumerate(keywords, 1):
        flat[f'keyword_{i}'] = kw.get('keyword', '')
        flat[f'keyword_{i}_count'] = kw.get('count', 0)
    
    return flat


def analyze_batch(domains: List[str], output_dir: Path, delay: float = 2.0):
    """Analyze multiple domains and save results"""
    logger = get_logger()
    
    results = []
    csv_rows = []
    
    print(f"\n{'='*60}")
    print(f"BATCH ANALYSIS - {len(domains)} domains")
    print(f"{'='*60}\n")
    
    for i, domain in enumerate(domains, 1):
        print(f"[{i}/{len(domains)}] Analyzing {domain}...")
        
        try:
            # Fetch HTML
            url = normalize_url(domain)
            domain_clean = extract_domain(url)
            
            soup, status_code, raw_html = fetch_html(url)
            
            # Run analysis
            result = analyze_domain(domain_clean, soup, raw_html, url)
            result['fetch_status'] = status_code
            result['analyzed_at'] = datetime.now().isoformat()
            
            # Save individual JSON
            json_file = output_dir / f"{domain_clean.replace('.', '_')}.json"
            with open(json_file, 'w') as f:
                json.dump(result, f, indent=2)
            
            results.append(result)
            csv_rows.append(flatten_for_csv(result, domain_clean))
            
            logger.success(f"✅ {domain_clean}")
            
        except FetchError as e:
            logger.error(f"❌ {domain}: {e}")
            csv_rows.append({'domain': domain, 'status': 'failed', 'error': str(e)})
            
        except Exception as e:
            logger.error(f"❌ {domain}: Unexpected error - {e}")
            csv_rows.append({'domain': domain, 'status': 'failed', 'error': str(e)})
        
        # Rate limiting
        if i < len(domains):
            time.sleep(delay)
    
    return results, csv_rows


def save_csv(csv_rows: List[Dict], output_file: Path):
    """Save results to CSV"""
    if not csv_rows:
        return
    
    # Get all unique keys
    all_keys = set()
    for row in csv_rows:
        all_keys.update(row.keys())
    
    fieldnames = ['domain', 'status'] + sorted([k for k in all_keys if k not in ['domain', 'status']])
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(csv_rows)
    
    print(f"\n✅ CSV saved to: {output_file}")


def generate_summary(results: List[Dict]) -> Dict:
    """Generate summary statistics"""
    if not results:
        return {}
    
    summary = {
        'total_analyzed': len(results),
        'avg_local_dr': 0,
        'avg_word_count': 0,
        'cms_distribution': {},
        'schema_usage': 0,
        'avg_speed_score': 0,
    }
    
    dr_scores = []
    word_counts = []
    speed_scores = []
    
    for result in results:
        # DR
        dr = result.get('greyguru', {}).get('authority', {}).get('local_dr', 0)
        dr_scores.append(dr)
        
        # Word count
        wc = result.get('core', {}).get('word_count', 0)
        word_counts.append(wc)
        
        # CMS
        cms = result.get('greyguru', {}).get('tech_stack', {}).get('cms', 'Unknown')
        summary['cms_distribution'][cms] = summary['cms_distribution'].get(cms, 0) + 1
        
        # Schema
        schema_types = result.get('ninja', {}).get('schema', {}).get('schema_types', [])
        if schema_types:
            summary['schema_usage'] += 1
        
        # Speed
        speed = result.get('greyguru', {}).get('performance', {}).get('estimated_speed_score', 0)
        speed_scores.append(speed)
    
    summary['avg_local_dr'] = round(sum(dr_scores) / len(dr_scores), 2) if dr_scores else 0
    summary['avg_word_count'] = round(sum(word_counts) / len(word_counts), 0) if word_counts else 0
    summary['avg_speed_score'] = round(sum(speed_scores) / len(speed_scores), 2) if speed_scores else 0
    summary['schema_usage_pct'] = round(summary['schema_usage'] / len(results) * 100, 1) if results else 0
    
    return summary


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Batch SEO Analysis')
    parser.add_argument(
        '-i', '--input',
        default='domains.txt',
        help='Input file with domains (default: domains.txt)'
    )
    parser.add_argument(
        '-o', '--output',
        default='output',
        help='Output directory (default: output)'
    )
    parser.add_argument(
        '-d', '--delay',
        type=float,
        default=2.0,
        help='Delay between requests in seconds (default: 2.0)'
    )
    
    args = parser.parse_args()
    
    # Load domains
    domains = load_domains(args.input)
    if not domains:
        print(f"❌ No domains found in {args.input}")
        print("\nCreate a domains.txt file with one domain per line:")
        print("  example.com")
        print("  another-site.com")
        return
    
    # Create output directory
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Run batch analysis
    results, csv_rows = analyze_batch(domains, output_dir, args.delay)
    
    # Save CSV
    csv_file = output_dir / 'batch_results.csv'
    save_csv(csv_rows, csv_file)
    
    # Generate and save summary
    summary = generate_summary(results)
    summary_file = output_dir / 'summary.json'
    with open(summary_file, 'w') as f:
        json.dump(summary, f, indent=2)
    
    # Print summary
    print(f"\n{'='*60}")
    print("BATCH SUMMARY")
    print(f"{'='*60}")
    print(f"Total Analyzed: {summary.get('total_analyzed', 0)}")
    print(f"Avg Local DR: {summary.get('avg_local_dr', 0)}")
    print(f"Avg Word Count: {summary.get('avg_word_count', 0)}")
    print(f"Avg Speed Score: {summary.get('avg_speed_score', 0)}")
    print(f"Schema Usage: {summary.get('schema_usage_pct', 0)}%")
    print(f"\nCMS Distribution:")
    for cms, count in summary.get('cms_distribution', {}).items():
        print(f"  {cms}: {count}")
    print(f"{'='*60}\n")
    
    print(f"✅ All results saved to: {output_dir}")
    print(f"   - Individual JSON files")
    print(f"   - {csv_file.name}")
    print(f"   - {summary_file.name}")


if __name__ == "__main__":
    main()
