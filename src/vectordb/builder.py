"""
Vector database builder - converts scraped JSON to embeddings.
"""

import json
import logging
import re
from pathlib import Path
from typing import List, Dict
from tqdm import tqdm
from sentence_transformers import SentenceTransformer

from .chunker import TextChunker
from .database import VectorDatabase
from .config import VectorDBConfig

logger = logging.getLogger(__name__)


class VectorDatabaseBuilder:
    """
    Builds vector database from scraped content.
    """
    
    def __init__(self, config: VectorDBConfig):
        """
        Initialize the builder.
        
        Args:
            config: Vector database configuration
        """
        self.config = config
        
        # Initialize model
        logger.info(f"Loading model: {config.model_name}")
        self.model = SentenceTransformer(config.model_name)
        self.embedding_dim = self.model.get_sentence_embedding_dimension()
        logger.info(f"Model loaded. Embedding dimension: {self.embedding_dim}")
        
        # Initialize chunker
        self.chunker = TextChunker(
            chunk_size=config.chunk_size,
            chunk_overlap=config.chunk_overlap,
            embedding_model=self.model,
            model_name=config.model_name
        )
        
        # Initialize database
        self.db = VectorDatabase(config.to_dict())
    
    def build_from_json(self, json_file: Path, clear_existing: bool = False):
        """
        Build vector database from scraped JSON file.
        
        Args:
            json_file: Path to all_content.json
            clear_existing: Whether to clear existing data
        """
        logger.info(f"Building vector database from: {json_file}")
        
        # Load data
        with open(json_file, 'r', encoding='utf-8') as f:
            pages = json.load(f)
        
        logger.info(f"Loaded {len(pages)} pages")
        
        # Connect to database
        self.db.connect()
        
        try:
            # Ensure schema exists
            self.db.ensure_schema(self.embedding_dim)
            
            # Clear if requested
            if clear_existing:
                logger.info("Clearing existing data...")
                self.db.clear_table()
            
            # Process documents
            records = self._process_documents(pages)
            
            # Insert into database
            logger.info(f"Inserting {len(records)} chunks into database...")
            self.db.insert_embeddings(records)
            
            # Show stats
            stats = self.db.get_stats()
            logger.info("\n" + "="*60)
            logger.info("VECTOR DATABASE BUILD COMPLETE")
            logger.info("="*60)
            logger.info(f"Total documents: {stats['total_documents']}")
            logger.info(f"Total chunks: {stats['total_chunks']}")
            logger.info(f"Average chunk length: {stats['avg_chunk_length']} chars")
            logger.info(f"Embedding dimension: {self.embedding_dim}")
            logger.info(f"Model: {self.config.model_name}")
            logger.info("="*60)
            
        finally:
            self.db.disconnect()
    
    def _process_documents(self, pages: List[Dict]) -> List[Dict]:
        """
        Process documents: chunk and embed.
        
        Args:
            pages: List of page dictionaries
            
        Returns:
            List of records ready for insertion
        """
        all_records = []
        all_chunks = []
        chunk_metadata = []
        filtered_chunks = 0
        
        # Step 1: Chunk all documents
        logger.info("Chunking documents...")
        for page in tqdm(pages, desc="Chunking"):
            url = page.get('url', '')
            title = page.get('title', '')
            content = page.get('content', '')
            
            # Skip if content too short
            if len(content) < 50:
                continue
            
            # Chunk the content
            chunks = self.chunker.chunk_text(content)
            
            for idx, chunk in enumerate(chunks):
                if not self._is_quality_chunk(chunk):
                    filtered_chunks += 1
                    continue

                all_chunks.append(chunk)
                chunk_metadata.append({
                    'url': url,
                    'title': title,
                    'content': content[:1000],  # Store first 1000 chars of full content
                    'chunk_index': idx,
                    'total_chunks': len(chunks)
                })
        
        logger.info(f"Created {len(all_chunks)} chunks")
        if filtered_chunks:
            logger.info(f"Filtered out {filtered_chunks} low-information chunks")
        
        # Step 2: Generate embeddings
        logger.info("Generating embeddings...")
        embeddings = self.model.encode(
            all_chunks,
            show_progress_bar=True,
            batch_size=32,
            convert_to_numpy=True,
            normalize_embeddings=True
        )
        
        # Step 3: Prepare records
        logger.info("Preparing records...")
        for chunk, embedding, metadata in zip(all_chunks, embeddings, chunk_metadata):
            all_records.append({
                'url': metadata['url'],
                'title': metadata['title'],
                'content': metadata['content'],
                'chunk_text': chunk,
                'chunk_index': metadata['chunk_index'],
                'embedding': embedding.tolist(),
                'metadata': {
                    'total_chunks': metadata['total_chunks'],
                    'chunk_length': len(chunk)
                }
            })
        
        return all_records

    def _is_quality_chunk(self, chunk: str) -> bool:
        """
        Basic quality gate to avoid indexing noisy fragments.
        """
        if not chunk:
            return False

        text = chunk.strip()
        if len(text) < 40:
            return False

        alpha_chars = sum(1 for c in text if c.isalpha())
        if alpha_chars < 20:
            return False

        alpha_ratio = alpha_chars / len(text)
        if alpha_ratio < 0.45:
            return False

        unique_tokens = {token.lower() for token in re.findall(r"[A-Za-z]{2,}", text)}
        if len(unique_tokens) < 4:
            return False

        return True
