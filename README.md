# ReplyGrid Website Scraper 🤖

A robust, production-ready website scraping system designed to collect textual content from company websites. This forms the foundation of an AI-powered customer support agent that will answer user questions based on company knowledge.

## 📋 Overview

**ReplyGrid** is being built as a multi-channel AI customer support solution. This repository contains **Step 1: Website Crawling and Scraping** - the data collection module that prepares clean text data for future AI processing (RAG pipeline, vector embeddings, and chatbot deployment).

### What This Module Does

- 🔍 **Intelligent Crawling**: Automatically discovers and crawls internal pages starting from a root URL
- 📄 **Smart Content Extraction**: Extracts meaningful text content (headings, paragraphs, FAQs, descriptions)
- 🧹 **Content Cleaning**: Filters out navigation, footers, scripts, and other non-content elements
- 🌐 **Domain Boundary Respect**: Stays within the target domain, ignores external links
- 💾 **Structured Storage**: Saves data in clean JSON format with metadata
- ⚡ **Polite Crawling**: Implements delays and proper user-agent headers
- 📊 **Detailed Statistics**: Tracks crawling progress and provides comprehensive reports

## 🏗️ Architecture

```
ReplyGrid/
├── scraper/
│   ├── __init__.py         # Package initialization
│   ├── config.py           # Configuration management
│   ├── crawler.py          # Main crawling logic
│   ├── parser.py           # HTML content extraction
│   ├── storage.py          # Data persistence
│   └── utils.py            # Utility functions
├── data/                   # Output directory
│   └── scraped/           # Scraped content (auto-created)
│       ├── pages/         # Individual page JSON files
│       ├── scraping_summary.json
│       └── all_content.json
├── logs/                   # Log files (auto-created)
├── main.py                 # CLI entry point
├── pyproject.toml         # Project configuration
└── README.md              # This file
```

### Key Components

1. **Crawler** (`crawler.py`): Orchestrates the entire scraping process
2. **Parser** (`parser.py`): Extracts meaningful content from HTML
3. **Storage** (`storage.py`): Manages JSON output and file organization
4. **Config** (`config.py`): Centralized configuration with validation
5. **Utils** (`utils.py`): URL handling, text cleaning, and helpers

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- pip or uv package manager

### Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd ReplyGrid
   ```

2. **Install dependencies:**
   ```bash
   pip install -e .
   ```
   
   Or with uv (recommended):
   ```bash
   uv pip install -e .
   ```

### Basic Usage

**Scrape a website with default settings (100 pages max):**
```bash
python main.py https://example.com
```

**Scrape with custom parameters:**
```bash
python main.py https://example.com --max-pages 50 --output-dir my_data
```

**Enable verbose logging:**
```bash
python main.py https://example.com --verbose
```

## 📖 Detailed Usage

### Command-Line Options

```
python main.py <URL> [OPTIONS]

Required:
  URL                    Root URL to start scraping (e.g., https://example.com)

Options:
  --max-pages INT        Maximum number of pages to scrape (default: 100)
  --output-dir PATH      Output directory for scraped data (default: data/scraped)
  --delay FLOAT          Delay between requests in seconds (default: 1.0)
  --timeout INT          Request timeout in seconds (default: 30)
  --min-content-length   Minimum content length to save (default: 50)
  --verbose              Enable verbose logging
  --help                 Show help message
```

### Examples

**1. Scrape a local business website:**
```bash
python main.py https://mybusiness.com --max-pages 50
```

**2. Fast scraping with shorter delay (be responsible!):**
```bash
python main.py https://example.com --delay 0.5 --max-pages 30
```

**3. Scrape with custom output location:**
```bash
python main.py https://docs.example.com --output-dir docs_data --max-pages 200
```

**4. Debug mode with full logging:**
```bash
python main.py https://example.com --verbose
```

## 📁 Output Format

### Directory Structure

After scraping, you'll find:

```
data/scraped/
├── pages/                      # Individual page files
│   ├── about-us.json
│   ├── products.json
│   ├── contact.json
│   └── ...
├── scraping_summary.json       # Quick overview
└── all_content.json           # All pages in one file
```

### Individual Page Format

Each page is saved as a JSON file with this structure:

```json
{
  "url": "https://example.com/about",
  "title": "About Us - Example Company",
  "content": "Clean textual content extracted from the page...",
  "scraped_at": "2026-03-06T10:30:45.123456",
  "content_length": 1543
}
```

### Summary Format

`scraping_summary.json` provides an overview:

```json
{
  "scraped_at": "2026-03-06T10:35:12.123456",
  "total_pages": 47,
  "pages": [
    {
      "url": "https://example.com/about",
      "title": "About Us",
      "content_length": 1543
    },
    ...
  ]
}
```

## 🔧 Configuration

### Modifying Default Behavior

You can customize the scraper by editing `scraper/config.py` or by extending the `ScraperConfig` class:

```python
from scraper.config import ScraperConfig
from scraper.crawler import WebsiteCrawler

config = ScraperConfig(
    root_url="https://example.com",
    max_pages=150,
    request_delay=1.5,
    min_content_length=100,
    user_agent="MyBot/1.0"
)

crawler = WebsiteCrawler(config)
crawler.crawl()
```

### Advanced Configuration Options

- **allowed_extensions**: File extensions to scrape (default: HTML variants)
- **ignore_selectors**: CSS selectors for elements to ignore
- **min_content_length**: Minimum characters to save a page
- **timeout**: HTTP request timeout

### Customizing Content Extraction

To modify which HTML elements are extracted, edit the `ignore_selectors` in `config.py`:

```python
ignore_selectors = [
    'nav', 'header', 'footer', 'script', 'style',
    '.sidebar', '.comments', '.related-posts'
]
```

## 📊 Features

### ✅ Content Extraction
- ✅ Headings (h1-h6)
- ✅ Paragraphs
- ✅ Lists
- ✅ Tables
- ✅ Blockquotes
- ✅ Article content
- ✅ FAQ sections

### ✅ What Gets Filtered Out
- ✅ Navigation menus
- ✅ Headers and footers
- ✅ Scripts and styles
- ✅ Advertisements
- ✅ Cookie banners
- ✅ Social media widgets
- ✅ Comments sections

### ✅ URL Management
- ✅ Automatic link discovery
- ✅ Same-domain enforcement
- ✅ URL normalization
- ✅ Duplicate detection
- ✅ Query parameter handling
- ✅ Fragment removal

### ✅ Reliability
- ✅ Error handling and retry logic
- ✅ Timeout management
- ✅ Content-type validation
- ✅ HTTP status code handling
- ✅ Encoding detection
- ✅ Graceful interruption (Ctrl+C)

## 🧪 Testing

### Test with a Sample Website

You can test the scraper with freely available websites:

```bash
# Small documentation site
python main.py https://example.com --max-pages 10

# Python documentation (be respectful with limits!)
python main.py https://docs.python.org/3/tutorial/ --max-pages 20 --delay 2.0
```

### Expected Output

Upon successful scraping, you should see:

```
==============================================================
REPLYGRID WEBSITE SCRAPER
==============================================================
Root URL: https://example.com
Domain: example.com
Max pages: 100
Output directory: data/scraped
Request delay: 1.0s
==============================================================

2026-03-06 10:30:45 - Starting crawl from: https://example.com
[1/100] Processing: https://example.com
✓ Scraped: Home - Example Company (2534 chars)
[2/100] Processing: https://example.com/about
✓ Scraped: About Us (1543 chars)
...

==============================================================
CRAWLING STATISTICS
==============================================================
Pages successfully scraped: 47
Pages failed: 3
Total URLs visited: 50
Total content size: 125,432 characters
Average content per page: 2,668 characters
Time elapsed: 78.45 seconds
Output directory: data/scraped
==============================================================
```

## 🛠️ Development

### Code Quality Standards

This project follows enterprise-level Python standards:

- ✅ **Type Hints**: All functions have type annotations
- ✅ **Docstrings**: Comprehensive documentation
- ✅ **Logging**: Structured logging throughout
- ✅ **Error Handling**: Graceful error management
- ✅ **Separation of Concerns**: Modular architecture
- ✅ **Configuration Management**: Centralized config
- ✅ **PEP 8 Compliance**: Standard Python style

### Project Structure Rationale

- **`scraper/`**: Core module with single responsibilities
- **`config.py`**: Centralized configuration with validation
- **`crawler.py`**: Orchestration layer
- **`parser.py`**: Content extraction logic
- **`storage.py`**: Data persistence abstraction
- **`utils.py`**: Reusable utilities

## 🚦 Logging

Logs are saved to `logs/scraper.log` and include:

- URL processing status
- Errors and warnings
- Content extraction details
- Performance metrics

View logs in real-time:
```bash
tail -f logs/scraper.log
```

## ⚠️ Best Practices & Ethics

### Responsible Scraping

1. **Respect robots.txt**: Check site policies before scraping
2. **Use delays**: Default 1 second between requests
3. **Identify yourself**: Custom user-agent included
4. **Limit scope**: Use `--max-pages` appropriately
5. **Off-peak hours**: Scrape during low-traffic times
6. **Cache results**: Don't re-scrape unnecessarily

### Legal Considerations

- Only scrape publicly available content
- Respect copyright and terms of service
- Do not scrape personal or sensitive data
- Check with website owners when in doubt

## 🔮 Next Steps (Future Development)

This is **Step 1** of the ReplyGrid AI Support System. Future steps include:

1. ✅ **Step 1: Website Scraping** ← YOU ARE HERE
2. ⏳ **Step 2: Text Chunking & Processing**
3. ⏳ **Step 3: Vector Database Integration**
4. ⏳ **Step 4: RAG Pipeline Implementation**
5. ⏳ **Step 5: AI Model Integration**
6. ⏳ **Step 6: Website Chat Widget**
7. ⏳ **Step 7: Telegram Bot Integration**

## 📝 License

This project is part of the ReplyGrid customer support system.

## 🤝 Contributing

This is an internal project, but suggestions and improvements are welcome.

## 📧 Support

For questions or issues, contact the ReplyGrid team.

---

**Built with ❤️ for intelligent customer support**