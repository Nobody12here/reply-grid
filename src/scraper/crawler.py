"""
Website crawler module with URL management and crawling logic.
"""

import logging
import time
from typing import Set, Optional, List
from urllib.parse import urlparse
import requests
from requests.exceptions import RequestException

from .config import ScraperConfig
from .parser import ContentParser
from .storage import DataStorage
from .utils import normalize_url, is_same_domain, is_valid_url, make_absolute_url

logger = logging.getLogger(__name__)


class WebsiteCrawler:
    """
    Main crawler class that orchestrates the scraping process.
    """
    
    def __init__(self, config: ScraperConfig):
        """
        Initialize the crawler.
        
        Args:
            config: Scraper configuration object
        """
        self.config = config
        self.parser = ContentParser(ignore_selectors=config.ignore_selectors)
        self.storage = DataStorage(output_dir=config.output_dir)
        
        # URL management
        self.visited_urls: Set[str] = set()
        self.urls_to_visit: List[str] = [normalize_url(config.root_url)]
        
        # Statistics
        self.pages_scraped = 0
        self.pages_failed = 0
        
        # Session for requests
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': config.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        
        logger.info(f"Crawler initialized for domain: {config.domain}")
    
    def crawl(self) -> None:
        """
        Start the crawling process.
        """
        logger.info(f"Starting crawl from: {self.config.root_url}")
        logger.info(f"Max pages to scrape: {self.config.max_pages}")
        
        start_time = time.time()
        
        try:
            while self.urls_to_visit and self.pages_scraped < self.config.max_pages:
                url = self.urls_to_visit.pop(0)
                
                # Skip if already visited
                if url in self.visited_urls:
                    continue
                
                # Process the URL
                self._process_url(url)
                
                # Be polite: delay between requests
                if self.urls_to_visit:  # Don't delay after last page
                    time.sleep(self.config.request_delay)
        
        except KeyboardInterrupt:
            logger.warning("Crawling interrupted by user")
        
        except Exception as e:
            logger.error(f"Crawler error: {e}", exc_info=True)
        
        finally:
            # Save results
            self._finalize()
            
            # Print statistics
            elapsed_time = time.time() - start_time
            self._print_stats(elapsed_time)
    
    def _process_url(self, url: str) -> None:
        """
        Process a single URL: fetch, parse, extract links.
        
        Args:
            url: URL to process
        """
        logger.info(f"[{self.pages_scraped + 1}/{self.config.max_pages}] Processing: {url}")
        
        # Mark as visited
        self.visited_urls.add(url)
        
        try:
            # Fetch the page
            html_content = self._fetch_page(url)
            
            if not html_content:
                self.pages_failed += 1
                return
            
            # Parse content
            page_data = self.parser.parse(html_content, url)
            
            # Check minimum content length
            if len(page_data['content']) < self.config.min_content_length:
                logger.debug(f"Skipping page (content too short): {url}")
                return
            
            # Save the page
            self.storage.save_page(page_data)
            self.pages_scraped += 1
            
            logger.info(f"✓ Scraped: {page_data['title']} ({len(page_data['content'])} chars)")
            
            # Extract and queue new links
            self._extract_and_queue_links(html_content, url)
        
        except Exception as e:
            logger.error(f"Error processing {url}: {e}")
            self.pages_failed += 1
    
    def _fetch_page(self, url: str) -> Optional[str]:
        """
        Fetch HTML content from a URL.
        
        Args:
            url: URL to fetch
            
        Returns:
            HTML content or None if failed
        """
        try:
            response = self.session.get(
                url,
                timeout=self.config.timeout,
                allow_redirects=True
            )
            
            # Check if successful
            response.raise_for_status()
            
            # Check content type
            content_type = response.headers.get('Content-Type', '').lower()
            if 'text/html' not in content_type:
                logger.debug(f"Skipping non-HTML content: {url} ({content_type})")
                return None
            
            # Get encoding
            response.encoding = response.apparent_encoding
            
            return response.text
        
        except RequestException as e:
            logger.warning(f"Failed to fetch {url}: {e}")
            return None
        
        except Exception as e:
            logger.error(f"Unexpected error fetching {url}: {e}")
            return None
    
    def _extract_and_queue_links(self, html_content: str, base_url: str) -> None:
        """
        Extract links from HTML and add them to the queue.
        
        Args:
            html_content: HTML content to parse
            base_url: Base URL for resolving relative links
        """
        from bs4 import BeautifulSoup
        
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find all links
            for link_tag in soup.find_all('a', href=True):
                href = link_tag['href']
                
                # Make absolute URL
                absolute_url = make_absolute_url(base_url, href)
                
                # Normalize URL
                normalized_url = normalize_url(absolute_url)
                
                # Check if valid for crawling
                if self._should_crawl_url(normalized_url):
                    if normalized_url not in self.visited_urls and normalized_url not in self.urls_to_visit:
                        self.urls_to_visit.append(normalized_url)
                        logger.debug(f"Queued: {normalized_url}")
        
        except Exception as e:
            logger.error(f"Error extracting links from {base_url}: {e}")
    
    def _should_crawl_url(self, url: str) -> bool:
        """
        Determine if a URL should be crawled.
        
        Args:
            url: URL to check
            
        Returns:
            True if URL should be crawled
        """
        # Must be same domain
        if not is_same_domain(url, self.config.root_url):
            return False
        
        # Must be valid URL
        if not is_valid_url(url, self.config.allowed_extensions):
            return False
        
        return True
    
    def _finalize(self) -> None:
        """
        Finalize the crawling process and save results.
        """
        logger.info("Finalizing crawl...")
        
        # Save summary and all content
        self.storage.save_summary()
        self.storage.save_all_content()
        
        logger.info("Crawl complete!")
    
    def _print_stats(self, elapsed_time: float) -> None:
        """
        Print crawling statistics.
        
        Args:
            elapsed_time: Time taken for crawling in seconds
        """
        stats = self.storage.get_stats()
        
        print("\n" + "="*60)
        print("CRAWLING STATISTICS")
        print("="*60)
        print(f"Pages successfully scraped: {self.pages_scraped}")
        print(f"Pages failed: {self.pages_failed}")
        print(f"Total URLs visited: {len(self.visited_urls)}")
        print(f"Total content size: {stats['total_content_length']:,} characters")
        print(f"Average content per page: {stats['average_content_length']:,} characters")
        print(f"Time elapsed: {elapsed_time:.2f} seconds")
        print(f"Output directory: {stats['output_dir']}")
        print("="*60 + "\n")
