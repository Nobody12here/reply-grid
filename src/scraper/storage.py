"""
Data storage module for saving scraped content.
"""

import json
import logging
from pathlib import Path
from typing import Dict, List
from datetime import datetime
from .utils import slugify

logger = logging.getLogger(__name__)


class DataStorage:
    """
    Handles storage of scraped data in JSON format.
    """
    
    def __init__(self, output_dir: str = "data/scraped"):
        """
        Initialize data storage.
        
        Args:
            output_dir: Directory to store scraped data
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories
        self.pages_dir = self.output_dir / "pages"
        self.pages_dir.mkdir(exist_ok=True)
        
        self.scraped_pages: List[Dict[str, str]] = []
        
        logger.info(f"Data storage initialized at: {self.output_dir}")
    
    def save_page(self, page_data: Dict[str, str]) -> None:
        """
        Save a single page's data.
        
        Args:
            page_data: Dictionary containing url, title, and content
        """
        try:
            # Add to in-memory list
            self.scraped_pages.append(page_data)
            
            # Generate filename from title or URL
            filename = self._generate_filename(page_data)
            filepath = self.pages_dir / filename
            
            # Add metadata
            page_data_with_meta = {
                **page_data,
                'scraped_at': datetime.now().isoformat(),
                'content_length': len(page_data.get('content', ''))
            }
            
            # Save individual page file
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(page_data_with_meta, f, indent=2, ensure_ascii=False)
            
            logger.debug(f"Saved page: {filepath}")
            
        except Exception as e:
            logger.error(f"Failed to save page {page_data.get('url')}: {e}")
    
    def save_summary(self) -> None:
        """
        Save a summary file with all scraped pages.
        """
        try:
            summary_file = self.output_dir / "scraping_summary.json"
            
            summary = {
                'scraped_at': datetime.now().isoformat(),
                'total_pages': len(self.scraped_pages),
                'pages': [
                    {
                        'url': page['url'],
                        'title': page['title'],
                        'content_length': len(page.get('content', ''))
                    }
                    for page in self.scraped_pages
                ]
            }
            
            with open(summary_file, 'w', encoding='utf-8') as f:
                json.dump(summary, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Saved scraping summary: {summary_file}")
            
        except Exception as e:
            logger.error(f"Failed to save summary: {e}")
    
    def save_all_content(self) -> None:
        """
        Save all scraped content in a single file.
        """
        try:
            all_content_file = self.output_dir / "all_content.json"
            
            with open(all_content_file, 'w', encoding='utf-8') as f:
                json.dump(self.scraped_pages, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Saved all content: {all_content_file}")
            
        except Exception as e:
            logger.error(f"Failed to save all content: {e}")
    
    def _generate_filename(self, page_data: Dict[str, str]) -> str:
        """
        Generate a unique filename for a page.
        
        Args:
            page_data: Page data dictionary
            
        Returns:
            Filename string
        """
        # Try to use title
        title = page_data.get('title', '')
        if title and title != "Untitled Page":
            base_name = slugify(title)
        else:
            # Use URL path
            url = page_data.get('url', '')
            from urllib.parse import urlparse
            path = urlparse(url).path
            base_name = slugify(path.strip('/').replace('/', '-'))
        
        # Ensure unique filename
        if not base_name:
            base_name = f"page_{len(self.scraped_pages)}"
        
        # Add number if file exists
        filename = f"{base_name}.json"
        counter = 1
        while (self.pages_dir / filename).exists():
            filename = f"{base_name}_{counter}.json"
            counter += 1
        
        return filename
    
    def get_stats(self) -> Dict[str, any]:
        """
        Get statistics about scraped data.
        
        Returns:
            Dictionary with statistics
        """
        total_content_length = sum(len(page.get('content', '')) for page in self.scraped_pages)
        
        return {
            'total_pages': len(self.scraped_pages),
            'total_content_length': total_content_length,
            'average_content_length': total_content_length // len(self.scraped_pages) if self.scraped_pages else 0,
            'output_dir': str(self.output_dir)
        }
