"""
ReplyGrid Website Scraper - Main Entry Point

A robust website scraping system for collecting textual content
to power AI-driven customer support agents.
"""

import argparse
import logging
import sys
from pathlib import Path

from scraper.config import ScraperConfig
from scraper.crawler import WebsiteCrawler


def setup_logging(verbose: bool = False) -> None:
    """
    Configure logging for the application.
    
    Args:
        verbose: Enable verbose (DEBUG) logging
    """
    log_level = logging.DEBUG if verbose else logging.INFO
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    
    # File handler
    log_dir = Path('logs')
    log_dir.mkdir(exist_ok=True)
    file_handler = logging.FileHandler(log_dir / 'scraper.log', encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)
    
    # Reduce noise from libraries
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('requests').setLevel(logging.WARNING)


def parse_arguments() -> argparse.Namespace:
    """
    Parse command-line arguments.
    
    Returns:
        Parsed arguments
    """
    parser = argparse.ArgumentParser(
        description='ReplyGrid Website Scraper - Collect textual content from websites',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Scrape a website with default settings
  python main.py https://example.com
  
  # Scrape up to 50 pages with custom output directory
  python main.py https://cust.edu.pk --max-pages 50 --output-dir ./src/scraper/output/
  
  # Scrape with verbose logging and faster requests
  python main.py https://example.com --verbose --delay 0.5
        """
    )
    
    parser.add_argument(
        'url',
        type=str,
        help='Root URL to start scraping from (e.g., https://example.com)'
    )
    
    parser.add_argument(
        '--max-pages',
        type=int,
        default=100,
        help='Maximum number of pages to scrape (default: 100)'
    )
    
    parser.add_argument(
        '--output-dir',
        type=str,
        default='data/scraped',
        help='Output directory for scraped data (default: data/scraped)'
    )
    
    parser.add_argument(
        '--delay',
        type=float,
        default=1.0,
        help='Delay between requests in seconds (default: 1.0)'
    )
    
    parser.add_argument(
        '--timeout',
        type=int,
        default=30,
        help='Request timeout in seconds (default: 30)'
    )
    
    parser.add_argument(
        '--min-content-length',
        type=int,
        default=50,
        help='Minimum content length to save a page (default: 50)'
    )
    
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    
    return parser.parse_args()


def main() -> int:
    """
    Main application entry point.
    
    Returns:
        Exit code (0 for success, 1 for error)
    """
    # Parse arguments
    args = parse_arguments()
    
    # Setup logging
    setup_logging(verbose=args.verbose)
    
    logger = logging.getLogger(__name__)
    
    try:
        # Create configuration
        config = ScraperConfig(
            root_url=args.url,
            max_pages=args.max_pages,
            output_dir=args.output_dir,
            request_delay=args.delay,
            timeout=args.timeout,
            min_content_length=args.min_content_length,
            verbose=args.verbose
        )
        
        # Display configuration
        print("\n" + "="*60)
        print("REPLYGRID WEBSITE SCRAPER")
        print("="*60)
        print(f"Root URL: {config.root_url}")
        print(f"Domain: {config.domain}")
        print(f"Max pages: {config.max_pages}")
        print(f"Output directory: {config.output_dir}")
        print(f"Request delay: {config.request_delay}s")
        print("="*60 + "\n")
        
        # Create and run crawler
        crawler = WebsiteCrawler(config)
        crawler.crawl()
        
        return 0
    
    except KeyboardInterrupt:
        logger.warning("\nScraping interrupted by user")
        return 130  # Standard exit code for Ctrl+C
    
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        print(f"\n❌ Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
