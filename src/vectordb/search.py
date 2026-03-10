"""
Vector search functionality for querying the database.
"""

import logging
import re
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
        min_similarity: float = 0.2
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
        candidate_k = max(top_k * 3, top_k + 5)
        results = self.db.search_similar(
            query_embedding=query_embedding.tolist(),
            top_k=candidate_k,
            min_similarity=min_similarity
        )

        return self._deduplicate_results(results, top_k)

    def _deduplicate_results(self, results: List[Dict], top_k: int) -> List[Dict]:
        """
        Remove duplicate/noisy chunks before returning final top_k.
        """
        deduped: List[Dict] = []
        seen = set()

        for result in results:
            chunk_text = (result.get('chunk_text') or '').strip()
            if len(chunk_text) < 20:
                continue

            fingerprint = self._chunk_fingerprint(chunk_text)
            key = (result.get('url', ''), fingerprint)

            if key in seen:
                continue

            seen.add(key)
            deduped.append(result)

            if len(deduped) >= top_k:
                break

        return deduped

    def _chunk_fingerprint(self, text: str) -> str:
        """
        Generate a stable chunk fingerprint for near-identical text dedup.
        """
        normalized = re.sub(r"\s+", " ", text.lower()).strip()
        normalized = re.sub(r"[^a-z0-9\s]", "", normalized)
        return normalized[:220]
    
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
