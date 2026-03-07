# 🚀 Quick Start Guide

This guide will help you get started with the ReplyGrid Website Scraper in 5 minutes.

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Run Your First Scrape

```bash
python main.py https://example.com --max-pages 5
```

## Step 3: Check the Results

```bash
# View the summary
cat data/scraped/scraping_summary.json

# List all scraped pages
ls data/scraped/pages/
```

## Common Use Cases

### Scrape a Documentation Site
```bash
python main.py https://docs.yourcompany.com --max-pages 50 --delay 1.5
```

### Scrape for FAQ Content
```bash
python main.py https://yourcompany.com/support --max-pages 30 --output-dir faq_data
```

### Quick Test (5 pages)
```bash
python main.py https://example.com --max-pages 5 --verbose
```

## Programmatic Usage

Create a Python script:

```python
from scraper.config import ScraperConfig
from scraper.crawler import WebsiteCrawler

config = ScraperConfig(
    root_url="https://example.com",
    max_pages=20
)

crawler = WebsiteCrawler(config)
crawler.crawl()
```

## Troubleshooting

### Issue: "Module not found"
**Solution**: Install dependencies
```bash
pip install -r requirements.txt
```

### Issue: "Connection timeout"
**Solution**: Increase timeout
```bash
python main.py https://example.com --timeout 60
```

### Issue: "Too many pages to scrape"
**Solution**: Reduce max-pages
```bash
python main.py https://example.com --max-pages 20
```

## Next Steps

1. ✅ Read the full [README.md](README.md) for detailed documentation
2. ✅ Customize configuration in `scraper/config.py`
3. ✅ Check example usage in `example_usage.py`
4. ✅ Review logs in `logs/scraper.log`

## Support

If you encounter issues:
1. Check logs: `cat logs/scraper.log`
2. Run with verbose mode: `--verbose`
3. Test with a simple site first: `https://example.com`
