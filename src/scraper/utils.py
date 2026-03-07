"""
Utility functions for URL handling and text processing.
"""

import re
from typing import Optional, Set
from urllib.parse import urljoin, urlparse, urldefrag


def normalize_url(url: str) -> str:
    """
    Normalize a URL by removing fragments and trailing slashes.
    
    Args:
        url: The URL to normalize
        
    Returns:
        Normalized URL string
    """
    # Remove fragment identifier
    url, _ = urldefrag(url)
    
    # Remove trailing slash (except for root)
    parsed = urlparse(url)
    if parsed.path != '/' and parsed.path.endswith('/'):
        parsed = parsed._replace(path=parsed.path.rstrip('/'))
        url = parsed.geturl()
    
    return url


def is_same_domain(url1: str, url2: str) -> bool:
    """
    Check if two URLs belong to the same domain.
    
    Args:
        url1: First URL
        url2: Second URL
        
    Returns:
        True if both URLs are from the same domain
    """
    domain1 = urlparse(url1).netloc
    domain2 = urlparse(url2).netloc
    return domain1 == domain2


def is_valid_url(url: str, allowed_extensions: Set[str]) -> bool:
    """
    Check if URL is valid for scraping.
    
    Args:
        url: The URL to validate
        allowed_extensions: Set of allowed file extensions
        
    Returns:
        True if URL is valid for scraping
    """
    parsed = urlparse(url)
    
    # Must have scheme and netloc
    if not parsed.scheme or not parsed.netloc:
        return False
    
    # Only HTTP(S) protocols
    if parsed.scheme not in ('http', 'https'):
        return False
    
    # Check file extension
    path = parsed.path.lower()
    
    # Get extension
    if '.' in path.split('/')[-1]:
        ext = '.' + path.split('.')[-1]
        if ext not in allowed_extensions:
            return False
    
    # Exclude common non-HTML resources
    excluded_patterns = [
        r'\.(jpg|jpeg|png|gif|svg|ico|pdf|zip|json|xml|css|js|webp)$',
        r'/(download|api|feed)/',
        r'\?download=',
    ]
    
    for pattern in excluded_patterns:
        if re.search(pattern, path, re.IGNORECASE):
            return False
    
    return True


def make_absolute_url(base_url: str, url: str) -> str:
    """
    Convert a relative URL to an absolute URL.
    
    Args:
        base_url: The base URL
        url: The URL to convert (may be relative or absolute)
        
    Returns:
        Absolute URL
    """
    return urljoin(base_url, url)


def clean_text(text: str) -> str:
    """
    Clean and normalize text content.
    
    Args:
        text: Raw text content
        
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove leading/trailing whitespace
    text = text.strip()
    
    return text


def slugify(text: str, max_length: int = 50) -> str:
    """
    Convert text to a URL-safe slug.
    
    Args:
        text: Text to slugify
        max_length: Maximum length of slug
        
    Returns:
        URL-safe slug
    """
    # Convert to lowercase
    text = text.lower()
    
    # Replace spaces and special chars with hyphens
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', '-', text)
    
    # Trim to max length
    text = text[:max_length].strip('-')
    
    return text
