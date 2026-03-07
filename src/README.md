# ReplyGrid AI Support System 🤖

A robust, production-ready AI-powered customer support system with website scraping, vector database, and semantic search capabilities. Designed to answer user questions based on company knowledge from website content.

## 📋 Overview

**ReplyGrid** is a multi-channel AI customer support solution with intelligent web scraping, vector embedding storage, and semantic search API. This repository currently includes:

1. **Website Crawling & Scraping** - Intelligent content extraction from company websites
2. **Vector Database** - PostgreSQL with pgvector for efficient semantic search
3. **FastAPI Server** - RESTful API for semantic question answering

### What This System Does

- 🔍 **Intelligent Crawling**: Automatically discovers and crawls internal pages from a root URL
- 📄 **Smart Content Extraction**: Extracts meaningful text content (headings, paragraphs, FAQs)
- 🧠 **Vector Embeddings**: Converts text into semantic vectors using sentence-transformers
- 🔎 **Semantic Search**: Finds relevant content using cosine similarity
- 🚀 **FastAPI Integration**: RESTful API for real-time question answering
- 💾 **Structured Storage**: PostgreSQL with pgvector extension
- 📊 **Detailed Statistics**: Comprehensive tracking and reporting

## 🏗️ Architecture

```
ReplyGrid/
├── scraper/                # Web scraping module
│   ├── __init__.py
│   ├── config.py
│   ├── crawler.py
│   ├── parser.py
│   ├── storage.py
│   └── utils.py
├── vectordb/               # Vector database module
│   ├── __init__.py
│   ├── config.py
│   ├── chunker.py         # Text chunking logic
│   ├── database.py        # PostgreSQL + pgvector operations
│   ├── builder.py         # Build vector DB from scraped content
│   └── search.py          # Semantic search interface
├── api/                    # FastAPI application
│   ├── __init__.py
│   ├── main.py            # API endpoints
│   └── models.py          # Pydantic models
├── scraper/output/         # Scraped content (auto-created)
│   ├── pages/
│   ├── scraping_summary.json
│   └── all_content.json
├── logs/                   # Log files (auto-created)
├── main.py                 # Scraper CLI entry point
├── build_vectordb.py       # Build vector database
├── test_search.py          # Test semantic search
├── start_api.py            # Start FastAPI server
├── .env.example            # Environment template
├── pyproject.toml          # Project configuration
├── requirements.txt        # Python dependencies
├── README.md               # This file
└── SETUP_VECTORDB.md       # Vector DB setup guide
```

### Key Components

#### Scraper Module
1. **Crawler** (`crawler.py`): Orchestrates web scraping process
2. **Parser** (`parser.py`): Extracts meaningful content from HTML
3. **Storage** (`storage.py`): Manages JSON output
4. **Config** (`config.py`): Centralized configuration
5. **Utils** (`utils.py`): URL handling and text cleaning

#### Vector Database Module
1. **Chunker** (`chunker.py`): Splits text into semantic chunks
2. **Database** (`database.py`): PostgreSQL + pgvector operations
3. **Builder** (`builder.py`): Converts scraped data to embeddings
4. **Search** (`search.py`): High-level semantic search interface
5. **Config** (`config.py`): Database and model configuration

#### API Module
1. **Main** (`main.py`): FastAPI application with endpoints
2. **Models** (`models.py`): Pydantic request/response models

## 🚀 Quick Start

### Complete Workflow

**Step 1: Scrape Website**
```bash
# Install dependencies
pip install -r requirements.txt

# Scrape your target website
python main.py https://example.com --max-pages 100
```

**Step 2: Setup PostgreSQL + pgvector**
```bash
# Install PostgreSQL and pgvector (see SETUP_VECTORDB.md for details)
psql -U postgres -c "CREATE DATABASE replygrid;"
psql -U postgres -d replygrid -c "CREATE EXTENSION vector;"

# Configure environment
cp .env.example .env
# Edit .env and set DB_PASSWORD
```

**Step 3: Build Vector Database**
```bash
python build_vectordb.py
```

**Step 4: Test Search**
```bash
# Run test queries
python test_search.py

# Or interactive mode
python test_search.py --interactive
```

**Step 5: Start API Server**
```bash
python start_api.py --reload
```

**Step 6: Query the API**
```bash
curl -X POST "http://localhost:8000/search" \
  -H "Content-Type: application/json" \
  -d '{"query": "What are your products?", "top_k": 3}'
```

---

## 📚 Detailed Usage

### 1. Web Scraping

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

## 🧠 Vector Database & Semantic Search

After scraping content, you can build a vector database for semantic search:

### Prerequisites

- PostgreSQL 12+ with pgvector extension installed
- See [SETUP_VECTORDB.md](SETUP_VECTORDB.md) for detailed installation instructions

### Quick Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Setup database:**
   ```bash
   # Create database and enable pgvector
   psql -U postgres -c "CREATE DATABASE replygrid;"
   psql -U postgres -d replygrid -c "CREATE EXTENSION vector;"
   ```

3. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env and set your database password
   ```

4. **Build vector database:**
   ```bash
   python build_vectordb.py
   ```

### Test Semantic Search

```bash
# Run predefined test queries
python test_search.py

# Or interactive mode
python test_search.py --interactive
```

### Start FastAPI Server

```bash
# Development mode with auto-reload
python start_api.py --reload

# Or directly with uvicorn
uvicorn api.main:app --reload
```

API will be available at:
- **Base URL**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### API Endpoints

#### `POST /search` - Semantic Search
```bash
curl -X POST "http://localhost:8000/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the admission requirements?",
    "top_k": 3,
    "min_similarity": 0.3
  }'
```

Response:
```json
{
  "query": "What are the admission requirements?",
  "results": [
    {
      "url": "https://example.com/admissions",
      "title": "Admissions",
      "chunk_text": "Admission requirements include...",
      "similarity": 0.87,
      "metadata": {...}
    }
  ],
  "count": 3
}
```

#### `GET /search` - Simple Query
```bash
curl "http://localhost:8000/search?q=admission%20requirements&top_k=3"
```

#### `GET /health` - Health Check
```bash
curl http://localhost:8000/health
```

#### `GET /stats` - Database Statistics
```bash
curl http://localhost:8000/stats
```

## 🏗️ Complete Architecture

### Vector Database Pipeline

```
Scraped Content (JSON)
        ↓
Text Chunking (500 chars, 50 overlap)
        ↓
Embedding Generation (all-MiniLM-L6-v2)
        ↓
PostgreSQL + pgvector Storage
        ↓
FastAPI + Semantic Search
```

### Technology Stack

- **Web Scraping**: requests, BeautifulSoup4, lxml
- **Vector Database**: PostgreSQL + pgvector extension
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2)
- **API Framework**: FastAPI, uvicorn, pydantic
- **Search**: Cosine similarity with IVFFlat indexing

## 🔮 Project Roadmap

This is the ReplyGrid AI Support System development progress:

1. ✅ **Step 1: Website Scraping** - Complete
2. ✅ **Step 2: Vector Database** - Complete
3. ✅ **Step 3: Semantic Search API** - Complete
4. ⏳ **Step 4: RAG Pipeline Enhancement**
5. ⏳ **Step 5: AI Model Integration (OpenAI/Anthropic)**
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