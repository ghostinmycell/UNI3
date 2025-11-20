# SEO Unification Engine v1.0

A comprehensive, modular SEO analysis framework that combines three powerful engines:

- **ðŸ¥· SEO Ninja** - Deep meta, schema, NAP, and keyword analysis
- **ðŸ” GreyGuru** - Authority estimation, backlink intelligence, and tech stack detection  
- **ðŸŽ¯ Competitive Intel** - Reverse engineering and competitor insights

## Features

### SEO Ninja Engine
- Complete meta tag extraction and validation
- JSON-LD and microdata schema detection
- Open Graph and Twitter Card analysis
- NAP (Name, Address, Phone) extraction
- Detailed keyword density and prominence analysis
- Content quality metrics
- Technology stack detection
- Spam signal detection

### GreyGuru Engine
- **Authority Estimation**: Local DR, Domain Authority (DA), Page Authority (PA)
- **Backlink Analysis**: Referring domains, TLD distribution, link diversity
- **Trust & Citation Flow** estimates
- **Tech Stack Detection**: CMS, frameworks, libraries, analytics, CDN
- **Performance Estimation**: HTML size, resource counts, speed scores

### Competitive Intelligence Engine
- **Target Keyword Extraction**: Reverse engineer primary and secondary keywords
- **Content Strategy Analysis**: Depth, type, topic clustering
- **Conversion Element Detection**: CTAs, forms, phone/email links, booking widgets
- **Competitive Advantages**: Identify what the site does well
- **Opportunity Finder**: Detailed recommendations with impact levels

## Installation

```bash
# Clone or download the project
cd seo_engine

# Run the installation script (creates venv and installs dependencies)
python INSTALL.py
```

## Usage

### Basic Usage

```bash
# Analyze a single domain
python RUN.py example.com

# Verbose output
python RUN.py example.com -v

# Custom output directory
python RUN.py example.com -o my_reports
```

### Using the Virtual Environment Directly

```bash
# Activate virtual environment
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

# Run the analyzer
python run_unifier.py example.com
```

### Programmatic Usage

```python
from seo_engine.core.fetcher import fetch_html
from seo_engine.modules.analyzer import analyze_domain
from seo_engine.utils.url import normalize_url, extract_domain

# Import modules to register them
import seo_engine.modules.ninja
import seo_engine.modules.greyguru
import seo_engine.modules.competitive

# Analyze a domain
url = normalize_url("example.com")
domain = extract_domain(url)

soup, status_code, raw_html = fetch_html(url)
result = analyze_domain(domain, soup, raw_html, url)

print(result)
```

## Output Format

The engine generates comprehensive JSON reports with the following structure:

```json
{
  "domain": "example.com",
  "url": "https://example.com",
  "analysis_version": "1.0.0",
  "analyzed_at": "2024-11-20T10:30:00",
  "fetch_status": 200,
  
  "core": {
    "title": "Example Domain",
    "title_length": 14,
    "meta_description": "...",
    "word_count": 150,
    "h1_count": 1,
    "internal_link_count": 5,
    "external_link_count": 2,
    "top_keywords": [...]
  },
  
  "ninja": {
    "meta": {...},
    "schema": {...},
    "social": {...},
    "images": {...},
    "nap": {...},
    "keywords": [...],
    "content_metrics": {...},
    "tech_signals": {...},
    "spam_signals": {...}
  },
  
  "greyguru": {
    "backlinks": {...},
    "authority": {
      "local_dr": 45.2,
      "domain_authority_est": 48.5,
      "page_authority_est": 42.0,
      "trust_flow_est": 35.0,
      "citation_flow_est": 40.0
    },
    "tech_stack": {...},
    "performance": {...}
  },
  
  "competitive": {
    "target_keywords": {...},
    "content_strategy": {...},
    "conversion_elements": {...},
    "competitive_advantages": [...],
    "opportunities": [...]
  }
}
```

## Architecture

### Modular Plugin System

The engine uses a plugin registry system that allows easy addition of new analysis modules:

```python
from seo_engine.unified.registry import register_module

@register_module(
    name='my_module',
    description='My custom analysis',
    priority=50,  # Lower runs first
    enabled=True,
    dependencies=['ninja']  # Optional dependencies
)
def analyze(domain, soup, raw_html, context):
    # Access data from other modules via context
    basic_metrics = context.get('basic', {})
    
    # Perform analysis
    result = {
        'my_metric': 'value'
    }
    
    return result
```

### Project Structure

```
seo_engine/
â”œâ”€â”€ INSTALL.py                 # Installation script
â”œâ”€â”€ RUN.py                     # Convenience runner
â”œâ”€â”€ run_unifier.py            # Main entry point
â”œâ”€â”€ requirements.txt          # Dependencies
â”œâ”€â”€ seo_engine/              # Main package
â”‚   â”œâ”€â”€ __init__.py
â”‚   â”œâ”€â”€ core/                # Core functionality
â”‚   â”‚   â”œâ”€â”€ fetcher.py       # HTML fetching with retry logic
â”‚   â”‚   â””â”€â”€ parser.py        # HTML parsing utilities
â”‚   â”œâ”€â”€ unified/             # Plugin system
â”‚   â”‚   â””â”€â”€ registry.py      # Module registry
â”‚   â”œâ”€â”€ modules/             # Analysis modules
â”‚   â”‚   â”œâ”€â”€ analyzer.py      # Main orchestrator
â”‚   â”‚   â”œâ”€â”€ ninja.py         # SEO Ninja engine
â”‚   â”‚   â”œâ”€â”€ greyguru.py      # GreyGuru engine
â”‚   â”‚   â””â”€â”€ competitive.py   # Competitive Intel engine
â”‚   â””â”€â”€ utils/               # Utilities
â”‚       â”œâ”€â”€ config.py        # Configuration management
â”‚       â”œâ”€â”€ logger.py        # Logging utilities
â”‚       â”œâ”€â”€ file.py          # File I/O helpers
â”‚       â””â”€â”€ url.py           # URL manipulation
â””â”€â”€ output/                  # Generated reports
```

## Configuration

You can customize the engine behavior via the config system:

```python
from seo_engine.utils.config import get_config, set_config

# Get current config
config = get_config()
timeout = config.get('fetch.timeout')  # 30

# Update config
set_config({
    'fetch': {
        'timeout': 60,
        'max_retries': 5
    }
})
```

## Key Metrics Explained

### Authority Scores
- **Local DR**: Domain Rating estimate based on observable signals
- **Domain Authority**: Estimate of overall domain strength
- **Page Authority**: Estimate of specific page strength
- **Trust Flow**: Quality of backlinks (based on .gov, .edu, etc.)
- **Citation Flow**: Quantity of backlinks

*Note: These are estimates based on observable signals, not official Moz/Ahrefs scores*

### Content Quality Indicators
- **Content-to-Code Ratio**: Higher is better (more content vs HTML)
- **Thin Content Score**: 0-1 scale, 0 is best
- **Keyword Density**: Percentage of total words
- **Alt Coverage**: Percentage of images with alt text

### Performance Indicators
- **HTML Size**: Smaller is faster
- **Resource Counts**: Scripts, stylesheets, images
- **Estimated Speed Score**: 0-100, higher is better

## Adding Custom Modules

1. Create a new file in `seo_engine/modules/`
2. Import the registry decorator
3. Define your analysis function
4. Register it with the decorator
5. Import it in `run_unifier.py`

Example:

```python
# seo_engine/modules/my_custom.py
from ..unified.registry import register_module

@register_module(
    name='my_custom',
    description='My custom SEO checks',
    priority=60
)
def analyze(domain, soup, raw_html, context):
    # Your analysis logic here
    return {
        'custom_metric': 'value'
    }
```

Then import in `run_unifier.py`:

```python
import seo_engine.modules.my_custom
```

## Dependencies

- `beautifulsoup4==4.12.2` - HTML parsing
- `lxml==4.9.3` - Fast XML/HTML processing
- `requests==2.31.0` - HTTP requests

## Requirements

- Python 3.10 or higher
- Internet connection for live analysis

## Output Examples

### Analysis Summary (Console)

```
============================================================
ANALYSIS SUMMARY
============================================================
Domain: example.com
Title: Example Domain
Word Count: 150
H1 Count: 1
Internal Links: 5
External Links: 2

Estimated Authority:
  Local DR: 45.2
  Domain Authority: 48.5
  Page Authority: 42.0

CMS: WordPress

Top Opportunities (3):
  â€¢ Missing meta description (Impact: high)
  â€¢ Low alt text coverage (45%) (Impact: medium)
  â€¢ Thin content (150 words) (Impact: high)
============================================================
```

### JSON Report

Full JSON reports are saved to the `output/` directory with comprehensive data from all three engines.

## Troubleshooting

### ImportError or ModuleNotFoundError
Make sure you've run `INSTALL.py` first and are using the virtual environment.

### Connection Timeouts
Increase the timeout in config:
```python
config.set('fetch.timeout', 60)
```

### Rate Limiting
Add delays between requests if analyzing multiple domains.

## License

This is a custom SEO analysis framework. Use responsibly and respect website terms of service.

## Credits

Developed as a unified SEO analysis platform combining best practices from:
- SEO Ninja v1 (meta/schema/keyword analysis)
- GreyGuru (authority estimation and tech detection)
- Competitive Intelligence (reverse engineering)

---

**Version**: 1.0.0  
**Last Updated**: November 2024
