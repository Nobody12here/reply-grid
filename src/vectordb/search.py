"""
Vector search functionality for querying the database.
"""

import logging
from typing import List, Dict, Optional
from sentence_transformers import SentenceTransformer

from .database import VectorDatabase
from .config import VectorDBConfig

logger = logging.getLogger(__name__)


class VectorSearch:
    """
    Semantic search over vector database.
    """
    
    def __init__(self, config: VectorDBConfig):
        """
        Initialize vector search.
        
        Args:
            config: Vector database configuration
        """
        self.config = config
        
        # Load model
        logger.info(f"Loading model for search: {config.model_name}")
        self.model = SentenceTransformer(config.model_name)
        
        # Initialize database
        self.db = VectorDatabase(config.to_dict())
        self.db.connect()
    
    def search(
        self, 
        query: str, 
        top_k: Optional[int] = None,
        min_similarity: float = 0.0
    ) -> List[Dict]:
        """
        Search for relevant documents.
        
        Args:
            query: Search query
            top_k: Number of results (default from config)
            min_similarity: Minimum similarity threshold
            
        Returns:
            List of relevant documents with scores
        """
        if top_k is None:
            top_k = self.config.default_top_k
        
        # Generate query embedding
        query_embedding = self.model.encode(
            query,
            convert_to_numpy=True,
            normalize_embeddings=True
        )
        
        # Search database
        results = self.db.search_similar(
            query_embedding=query_embedding.tolist(),
            top_k=top_k,
            min_similarity=min_similarity
        )
        
        return results
    
    def close(self):
        """Close database connection."""
        self.db.disconnect()
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()


def search_documents(query: str, config: VectorDBConfig, top_k: int = 3) -> List[Dict]:
    """
    Convenience function for searching documents.
    
    Args:
        query: Search query
        config: Database configuration
        top_k: Number of results
        
    Returns:
        List of relevant documents
    """
    with VectorSearch(config) as searcher:
        return searcher.search(query, top_k=top_k)
