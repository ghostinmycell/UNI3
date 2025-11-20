# SEO Unification Engine - Quick Start Guide

## What You Have

A complete, working SEO analysis framework that combines:
- ðŸ¥· **SEO Ninja** - Deep SEO analysis (meta, schema, keywords, NAP)
- ðŸ” **GreyGuru** - Authority estimation & tech stack detection
- ðŸŽ¯ **Competitive Intel** - Reverse engineering & opportunity finder

## Installation (30 seconds)

```bash
# Extract the archive
unzip seo_unification_engine.zip
cd seo_engine

# Install (creates virtual environment and installs dependencies)
python INSTALL.py
```

That's it! You're ready to go.

## Usage

### Method 1: Quick Run (Recommended)

```bash
# Analyze any website
python RUN.py example.com

# With verbose output
python RUN.py example.com -v

# Custom output directory
python RUN.py example.com -o my_reports
```

### Method 2: Test with Demo

```bash
# Run the demo (works without internet)
python demo.py
```

This analyzes a sample HTML file and shows you what the engine can do.

### Method 3: Manual Virtual Environment

```bash
# Activate venv
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate  # Windows

# Run analyzer
python run_unifier.py yourdomain.com
```

## What You Get

Each analysis generates a comprehensive JSON report with:

### Core Metrics
- Title, meta description, word count
- Heading structure (H1-H6)
- Internal/external link counts
- Top keywords

### SEO Ninja Analysis
- All meta tags (title, description, robots, OG, Twitter)
- JSON-LD schema detection
- NAP extraction (Name, Address, Phone)
- Image analysis with alt text coverage
- Keyword density and distribution
- Content quality metrics
- Spam signal detection

### GreyGuru Intelligence
- **Authority Scores**: Local DR, Domain Authority, Page Authority
- **Trust/Citation Flow** estimates
- **Backlink Analysis**: Referring domains, TLD distribution
- **Tech Stack**: CMS, frameworks, analytics, CDN detection
- **Performance**: Speed estimates, resource counts

### Competitive Intelligence
- **Target Keywords**: Primary and secondary keyword extraction
- **Content Strategy**: Depth, type, topic clustering
- **Conversion Elements**: CTAs, forms, phone/email links
- **Competitive Advantages**: What the site does well
- **Opportunities**: Actionable recommendations with priority levels

## Output Location

Reports are saved to:
```
output/
â””â”€â”€ domainname_com.json
```

## Example Output

```json
{
  "domain": "example.com",
  "core": {
    "title": "Example Site",
    "word_count": 1500,
    "h1_count": 1,
    "internal_link_count": 25
  },
  "greyguru": {
    "authority": {
      "local_dr": 45.2,
      "domain_authority_est": 48.5
    },
    "tech_stack": {
      "cms": "WordPress",
      "analytics": ["Google Analytics"]
    }
  },
  "competitive": {
    "opportunities": [
      {
        "issue": "Missing alt text on 5 images",
        "impact": "medium",
        "fix": "Add descriptive alt text to all images"
      }
    ]
  }
}
```

## Project Structure

```
seo_engine/
â”œâ”€â”€ INSTALL.py           # One-command installer
â”œâ”€â”€ RUN.py               # Quick runner script
â”œâ”€â”€ demo.py              # Demo mode (works offline)
â”œâ”€â”€ run_unifier.py       # Main analysis script
â”œâ”€â”€ requirements.txt     # Python dependencies
â”œâ”€â”€ README.md            # Full documentation
â”œâ”€â”€ QUICKSTART.md        # This file
â”œâ”€â”€ seo_engine/          # Main package
â”‚   â”œâ”€â”€ core/            # HTML fetching & parsing
â”‚   â”œâ”€â”€ modules/         # Analysis engines
â”‚   â”œâ”€â”€ unified/         # Plugin system
â”‚   â””â”€â”€ utils/           # Utilities
â””â”€â”€ output/              # Generated reports
```

## Customization

### Change Timeout/Retries

Edit `seo_engine/utils/config.py` or:

```python
from seo_engine.utils.config import get_config

config = get_config()
config.set('fetch.timeout', 60)  # 60 second timeout
config.set('fetch.max_retries', 5)  # 5 retry attempts
```

### Add Custom Analysis Module

1. Create `seo_engine/modules/my_module.py`
2. Use the registry decorator:

```python
from ..unified.registry import register_module

@register_module(
    name='my_module',
    description='My custom analysis',
    priority=50
)
def analyze(domain, soup, raw_html, context):
    return {
        'my_metric': 'value'
    }
```

3. Import it in `run_unifier.py`:
```python
import seo_engine.modules.my_module
```

## Troubleshooting

### "Module not found" error
Run `python INSTALL.py` first

### Connection timeout
Increase timeout in config or check your internet

### Permission denied
Run with `sudo` or adjust file permissions

## What Makes This Unique?

1. **Modular Architecture**: Easy to extend with new analysis modules
2. **Three Engines in One**: Ninja + GreyGuru + Competitive Intel
3. **Authority Estimation**: Get DR/DA estimates without paid tools
4. **Actionable Insights**: Not just metrics, but specific recommendations
5. **Tech Stack Detection**: Identify CMS, frameworks, analytics
6. **Competitive Analysis**: Reverse engineer competitor strategies

## Requirements

- Python 3.10+
- Internet connection (for live analysis)
- 3 simple dependencies (beautifulsoup4, lxml, requests)

## Next Steps

1. **Run the demo**: `python demo.py` to see it in action
2. **Analyze a site**: `python RUN.py yoursite.com`
3. **Read full docs**: Check `README.md` for advanced usage
4. **Customize**: Add your own analysis modules
5. **Integrate**: Use programmatically in your own scripts

## Support

For questions or issues:
1. Check `README.md` for detailed documentation
2. Review the code - it's well-commented
3. Test with `demo.py` to verify installation

## Pro Tips

- Run `python RUN.py -v domain.com` for verbose logging
- Check `output/demo_analysis.json` to see full report structure
- The registry system at `seo_engine/unified/registry.py` is the heart of the plugin architecture
- Each engine (ninja, greyguru, competitive) is independent and can be disabled

---

**Enjoy your SEO analysis!** ðŸš€

Generated: November 2024  
Version: 1.0.0
