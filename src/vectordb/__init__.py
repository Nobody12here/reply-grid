"""
Vector Database Module for ReplyGrid

Converts scraped content to vector embeddings using sentence-transformers
and stores in PostgreSQL with pgvector extension.
"""

__version__ = "0.1.0"

from .builder import VectorDatabaseBuilder
from .search import VectorSearch

__all__ = ["VectorDatabaseBuilder", "VectorSearch"]
