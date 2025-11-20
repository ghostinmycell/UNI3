#!/usr/bin/env python3
"""
SEO Engine Demo - Test with local HTML files
"""
import sys
from pathlib import Path
from bs4 import BeautifulSoup

from seo_engine.modules.analyzer import analyze_domain
from seo_engine.utils.file import save_json
from seo_engine.utils.logger import get_logger

# Import modules to register them
import seo_engine.modules.ninja
import seo_engine.modules.greyguru
import seo_engine.modules.competitive


def create_demo_html():
    """Create a sample HTML file for testing"""
    return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="Professional web design services in San Francisco. Creating beautiful, responsive websites for businesses since 2015.">
    <meta name="keywords" content="web design, san francisco, responsive design, SEO">
    <meta property="og:title" content="Professional Web Design Services">
    <meta property="og:description" content="Award-winning web design agency">
    <meta name="generator" content="WordPress 6.4">
    <title>Professional Web Design Services | San Francisco Agency</title>
    <link rel="canonical" href="https://demo-site.com/">
</head>
<body>
    <header>
        <h1>Professional Web Design Services</h1>
        <nav>
            <a href="/">Home</a>
            <a href="/services">Services</a>
            <a href="/portfolio">Portfolio</a>
            <a href="/contact">Contact</a>
        </nav>
    </header>
    
    <main>
        <section>
            <h2>Why Choose Us?</h2>
            <p>We are a leading web design agency based in San Francisco, specializing in creating stunning, 
            responsive websites that drive results. With over 10 years of experience, we've helped hundreds 
            of businesses establish their online presence.</p>
            
            <p>Our team of expert designers and developers work closely with clients to understand their unique 
            needs and deliver custom solutions that exceed expectations. From small business websites to large 
            e-commerce platforms, we have the expertise to bring your vision to life.</p>
        </section>
        
        <section>
            <h2>Our Services</h2>
            <h3>Web Design</h3>
            <p>Beautiful, user-friendly designs that engage your audience.</p>
            
            <h3>Web Development</h3>
            <p>Robust, scalable websites built with the latest technologies.</p>
            
            <h3>SEO Optimization</h3>
            <p>Improve your search engine rankings and drive organic traffic.</p>
            
            <h3>E-commerce Solutions</h3>
            <p>Powerful online stores that convert visitors into customers.</p>
        </section>
        
        <section>
            <h2>Featured Work</h2>
            <div class="portfolio">
                <img src="/images/project1.jpg" alt="E-commerce website design for fashion brand">
                <img src="/images/project2.jpg" alt="Corporate website for tech startup">
                <img src="/images/project3.jpg" alt="Restaurant website with online ordering">
            </div>
        </section>
        
        <section>
            <h2>Client Testimonials</h2>
            <blockquote>
                <p>"The team delivered an amazing website that perfectly captures our brand. 
                Highly recommended!" - John Smith, CEO</p>
            </blockquote>
        </section>
        
        <section>
            <h2>Contact Us</h2>
            <p>Ready to start your project? Get in touch today!</p>
            <p>Phone: (415) 555-0123</p>
            <p>Email: info@demo-site.com</p>
            <p>Address: 123 Market Street, San Francisco, CA 94103</p>
            <form>
                <input type="text" name="name" placeholder="Your Name">
                <input type="email" name="email" placeholder="Your Email">
                <textarea name="message" placeholder="Your Message"></textarea>
                <button type="submit">Send Message</button>
            </form>
            <a href="tel:4155550123">Call Now</a>
            <a href="mailto:info@demo-site.com">Email Us</a>
        </section>
    </main>
    
    <footer>
        <p>&copy; 2024 Demo Site. All rights reserved.</p>
        <a href="https://facebook.com/demosite">Facebook</a>
        <a href="https://twitter.com/demosite">Twitter</a>
        <a href="https://linkedin.com/company/demosite">LinkedIn</a>
    </footer>
    
    <!-- Analytics -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=UA-XXXXX-Y"></script>
    <script>
        window.dataLayer = window.dataLayer || [];
        function gtag(){dataLayer.push(arguments);}
        gtag('js', new Date());
        gtag('config', 'UA-XXXXX-Y');
    </script>
    
    <!-- Schema.org markup -->
    <script type="application/ld+json">
    {
      "@context": "https://schema.org",
      "@type": "LocalBusiness",
      "name": "Demo Web Design Agency",
      "description": "Professional web design services in San Francisco",
      "address": {
        "@type": "PostalAddress",
        "streetAddress": "123 Market Street",
        "addressLocality": "San Francisco",
        "addressRegion": "CA",
        "postalCode": "94103",
        "addressCountry": "US"
      },
      "telephone": "(415) 555-0123",
      "email": "info@demo-site.com",
      "url": "https://demo-site.com",
      "priceRange": "$$"
    }
    </script>
</body>
</html>
    """


def main():
    logger = get_logger()
    
    print("=" * 60)
    print("SEO UNIFICATION ENGINE - DEMO MODE")
    print("Testing with sample HTML")
    print("=" * 60)
    print()
    
    # Create demo HTML
    html_content = create_demo_html()
    
    # Parse with BeautifulSoup
    soup = BeautifulSoup(html_content, 'lxml')
    
    # Analyze
    logger.info("Running analysis on demo HTML...")
    result = analyze_domain('demo-site.com', soup, html_content, 'https://demo-site.com')
    
    # Save results
    output_dir = Path('output')
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / 'demo_analysis.json'
    save_json(output_file, result)
    
    logger.success(f"Analysis saved to {output_file}")
    
    # Print summary
    print("\n" + "=" * 60)
    print("DEMO ANALYSIS SUMMARY")
    print("=" * 60)
    
    core = result.get('core', {})
    print(f"\nCore Metrics:")
    print(f"  Title: {core.get('title')}")
    print(f"  Title Length: {core.get('title_length')} chars")
    print(f"  Meta Description: {core.get('meta_description')[:50]}...")
    print(f"  Word Count: {core.get('word_count')}")
    print(f"  H1 Count: {core.get('h1_count')}")
    print(f"  H2 Count: {core.get('h2_count')}")
    print(f"  Internal Links: {core.get('internal_link_count')}")
    print(f"  External Links: {core.get('external_link_count')}")
    
    # Ninja results
    ninja = result.get('ninja', {})
    schema_types = ninja.get('schema', {}).get('schema_types', [])
    print(f"\nNinja Results:")
    print(f"  Schema Types: {', '.join(schema_types) if schema_types else 'None'}")
    print(f"  NAP Phones: {len(ninja.get('nap', {}).get('phones', []))}")
    print(f"  NAP Emails: {len(ninja.get('nap', {}).get('emails', []))}")
    print(f"  Images Alt Coverage: {ninja.get('images', {}).get('alt_coverage_pct', 0)}%")
    
    # GreyGuru results
    greyguru = result.get('greyguru', {})
    authority = greyguru.get('authority', {})
    tech = greyguru.get('tech_stack', {})
    print(f"\nGreyGuru Authority:")
    print(f"  Local DR: {authority.get('local_dr', 0)}")
    print(f"  Domain Authority Est: {authority.get('domain_authority_est', 0)}")
    print(f"  Page Authority Est: {authority.get('page_authority_est', 0)}")
    print(f"\nTech Stack:")
    print(f"  CMS: {tech.get('cms', 'Unknown')}")
    print(f"  Analytics: {', '.join(tech.get('analytics', [])) if tech.get('analytics') else 'None'}")
    
    # Competitive results
    competitive = result.get('competitive', {})
    content_strategy = competitive.get('content_strategy', {})
    opportunities = competitive.get('opportunities', [])
    advantages = competitive.get('competitive_advantages', [])
    
    print(f"\nCompetitive Intelligence:")
    print(f"  Content Depth: {content_strategy.get('content_depth')}")
    print(f"  Content Type: {content_strategy.get('content_type')}")
    print(f"  Conversion Forms: {competitive.get('conversion_elements', {}).get('forms', 0)}")
    print(f"  Phone Links: {competitive.get('conversion_elements', {}).get('phone_links', 0)}")
    
    if advantages:
        print(f"\n  Competitive Advantages:")
        for adv in advantages:
            print(f"    âœ“ {adv}")
    
    if opportunities:
        print(f"\n  Opportunities ({len(opportunities)}):")
        for opp in opportunities[:5]:
            print(f"    â€¢ {opp.get('issue')} (Impact: {opp.get('impact')})")
            print(f"      Fix: {opp.get('fix')}")
    
    print("\n" + "=" * 60)
    print(f"Full report saved to: {output_file}")
    print("=" * 60)
    print()


if __name__ == "__main__":
    main()
