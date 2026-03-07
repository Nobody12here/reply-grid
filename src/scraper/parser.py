"""
HTML content parsing and extraction module.
"""

import logging
from typing import Dict, List, Optional
from bs4 import BeautifulSoup, Tag
from .utils import clean_text

logger = logging.getLogger(__name__)


class ContentParser:
    """
    Extracts meaningful textual content from HTML pages.
    """
    
    def __init__(self, ignore_selectors: Optional[List[str]] = None):
        """
        Initialize the content parser.
        
        Args:
            ignore_selectors: CSS selectors for elements to ignore
        """
        self.ignore_selectors = ignore_selectors or []
    
    def parse(self, html_content: str, url: str) -> Dict[str, str]:
        """
        Parse HTML content and extract structured information.
        
        Args:
            html_content: Raw HTML content
            url: URL of the page
            
        Returns:
            Dictionary containing url, title, and content
        """
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Remove unwanted elements
        self._remove_unwanted_elements(soup)
        
        # Extract title
        title = self._extract_title(soup)
        
        # Extract main content
        content = self._extract_content(soup)
        
        return {
            'url': url,
            'title': title,
            'content': content
        }
    
    def _remove_unwanted_elements(self, soup: BeautifulSoup) -> None:
        """
        Remove unwanted HTML elements from the soup.
        
        Args:
            soup: BeautifulSoup object to modify
        """
        # Remove elements by tag name
        unwanted_tags = ['script', 'style', 'noscript', 'iframe', 'svg']
        for tag in unwanted_tags:
            for element in soup.find_all(tag):
                element.decompose()
        
        # Remove elements by CSS selector
        for selector in self.ignore_selectors:
            for element in soup.select(selector):
                element.decompose()
        
        # Remove comments
        for comment in soup.find_all(string=lambda text: isinstance(text, str) and text.strip().startswith('<!--')):
            comment.extract()
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """
        Extract page title.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Page title or empty string
        """
        # Try <title> tag
        title_tag = soup.find('title')
        if title_tag and title_tag.string:
            return clean_text(title_tag.string)
        
        # Try <h1> tag
        h1_tag = soup.find('h1')
        if h1_tag:
            return clean_text(h1_tag.get_text())
        
        # Try og:title meta tag
        og_title = soup.find('meta', property='og:title')
        if og_title and og_title.get('content'):
            return clean_text(og_title['content'])
        
        return "Untitled Page"
    
    def _extract_content(self, soup: BeautifulSoup) -> str:
        """
        Extract main textual content from the page.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Cleaned text content
        """
        content_parts = []
        
        # Try to find main content area
        main_content = self._find_main_content(soup)
        
        if main_content:
            content_parts.extend(self._extract_text_from_element(main_content))
        else:
            # Fallback: extract from body
            body = soup.find('body')
            if body:
                content_parts.extend(self._extract_text_from_element(body))
            else:
                # Last resort: get all text
                content_parts.append(soup.get_text())
        
        # Join and clean
        text = '\n\n'.join(content_parts)
        text = clean_text(text)
        
        # Remove excessive newlines
        while '\n\n\n' in text:
            text = text.replace('\n\n\n', '\n\n')
        
        return text
    
    def _find_main_content(self, soup: BeautifulSoup) -> Optional[Tag]:
        """
        Try to identify the main content area.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Main content element or None
        """
        # Common selectors for main content
        main_selectors = [
            'main',
            'article',
            '[role="main"]',
            '#main',
            '#content',
            '.main-content',
            '.content',
            '.article-content',
        ]
        
        for selector in main_selectors:
            element = soup.select_one(selector)
            if element:
                logger.debug(f"Found main content using selector: {selector}")
                return element
        
        return None
    
    def _extract_text_from_element(self, element: Tag) -> List[str]:
        """
        Extract text content from an element, preserving structure.
        
        Args:
            element: BeautifulSoup element
            
        Returns:
            List of text segments
        """
        content_parts = []
        
        # Important heading and paragraph tags
        content_tags = ['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'li', 'td', 'th', 'blockquote']
        
        for tag in element.find_all(content_tags):
            text = clean_text(tag.get_text())
            if text and len(text) > 0:
                content_parts.append(text)
        
        # If no structured content found, get all text
        if not content_parts:
            text = clean_text(element.get_text())
            if text:
                content_parts.append(text)
        
        return content_parts
