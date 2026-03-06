"""
Example script demonstrating programmatic usage of the scraper.
"""

import logging
from scraper.config import ScraperConfig
from scraper.crawler import WebsiteCrawler


def setup_logging():
    """Configure basic logging."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )


def main():
    """Run example scraping task."""
    setup_logging()
    
    print("="*60)
    print("ReplyGrid Scraper - Example Usage")
    print("="*60)
    
    # Configure the scraper
    config = ScraperConfig(
        root_url="https://example.com",  # Change this to your target URL
        max_pages=10,                     # Limit for testing
        request_delay=1.0,                # Be polite
        output_dir="data/example_scrape", # Custom output directory
        min_content_length=50,            # Minimum content length
        verbose=True
    )
    
    print(f"\nTarget: {config.root_url}")
    print(f"Domain: {config.domain}")
    print(f"Max pages: {config.max_pages}")
    print(f"Output: {config.output_dir}\n")
    
    # Create and run the crawler
    try:
        crawler = WebsiteCrawler(config)
        crawler.crawl()
        
        print("\n✅ Scraping completed successfully!")
        print(f"📁 Check results in: {config.output_dir}")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Scraping interrupted by user")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise


if __name__ == "__main__":
    main()
