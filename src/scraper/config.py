"""
Configuration management for the scraper module.
"""

from dataclasses import dataclass, field
from typing import List, Set
from urllib.parse import urlparse


@dataclass
class ScraperConfig:
    """Configuration settings for the website scraper."""
    
    # Starting URL for crawling
    root_url: str
    
    # Maximum number of pages to scrape
    max_pages: int = 100
    
    # Delay between requests (seconds) to be polite
    request_delay: float = 1.0
    
    # Request timeout (seconds)
    timeout: int = 30
    
    # User agent string
    user_agent: str = "ReplyGrid-Bot/1.0 (AI Support Agent Crawler)"
    
    # Output directory for scraped data
    output_dir: str = "data/scraped"
    
    # Allowed file extensions to scrape
    allowed_extensions: Set[str] = field(default_factory=lambda: {
        '', '.html', '.htm', '.php', '.asp', '.aspx', '.jsp'
    })
    
    # Content selectors to ignore (CSS selectors)
    ignore_selectors: List[str] = field(default_factory=lambda: [
        'nav', 'header', 'footer', 'script', 'style', 
        'noscript', 'iframe', '.menu', '.navigation', 
        '.sidebar', '.cookie-banner', '.ads'
    ])
    
    # Minimum content length (characters) to save
    min_content_length: int = 50
    
    # Enable verbose logging
    verbose: bool = True
    
    def __post_init__(self):
        """Validate and normalize configuration after initialization."""
        if not self.root_url:
            raise ValueError("root_url cannot be empty")
        
        # Normalize root URL
        parsed = urlparse(self.root_url)
        if not parsed.scheme:
            self.root_url = f"https://{self.root_url}"
        
        # Ensure max_pages is positive
        if self.max_pages <= 0:
            raise ValueError("max_pages must be positive")
    
    @property
    def domain(self) -> str:
        """Extract domain from root URL."""
        parsed = urlparse(self.root_url)
        return parsed.netloc
    
    @property
    def base_url(self) -> str:
        """Get base URL (scheme + domain)."""
        parsed = urlparse(self.root_url)
        return f"{parsed.scheme}://{parsed.netloc}"
