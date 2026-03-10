"""
Database operations for vector storage and retrieval.
"""

import json
import logging
from typing import List, Dict, Optional
import psycopg2
from psycopg2.extras import execute_values

logger = logging.getLogger(__name__)


class VectorDatabase:
    """
    Handles PostgreSQL operations with pgvector extension.
    """
    
    def __init__(self, db_config: dict):
        """
        Initialize database connection.
        
        Args:
            db_config: Database connection parameters
        """
        self.db_config = db_config
        self.conn = None
    
    def connect(self):
        """Establish database connection."""
        try:
            self.conn = psycopg2.connect(**self.db_config)
            logger.info("Database connection established")
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            raise
    
    def disconnect(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")
    
    def ensure_schema(self, embedding_dim: int = 384):
        """
        Create necessary tables and indexes if they don't exist.
        
        Args:
            embedding_dim: Dimension of embedding vectors
        """
        if not self.conn:
            self.connect()
        
        cur = self.conn.cursor()
        
        try:
            # Enable pgvector extension
            cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
            
            # Create table
            cur.execute(f"""
                CREATE TABLE IF NOT EXISTS document_embeddings (
                    id SERIAL PRIMARY KEY,
                    url TEXT NOT NULL,
                    title TEXT,
                    content TEXT,
                    chunk_text TEXT NOT NULL,
                    chunk_index INTEGER,
                    embedding vector({embedding_dim}),
                    metadata JSONB,
                    created_at TIMESTAMP DEFAULT NOW()
                );
            """)
            
            # Create indexes
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_embeddings_url 
                ON document_embeddings(url);
            """)
            
            # Create vector index for similarity search
            # Using ivfflat for good balance of speed and accuracy
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_embeddings_vector 
                ON document_embeddings 
                USING ivfflat (embedding vector_cosine_ops)
                WITH (lists = 100);
            """)
            
            self.conn.commit()
            logger.info("Database schema created successfully")
            
        except Exception as e:
            self.conn.rollback()
            logger.error(f"Failed to create schema: {e}")
            raise
        finally:
            cur.close()
    
    def clear_table(self):
        """Clear all data from the table."""
        if not self.conn:
            self.connect()
        
        cur = self.conn.cursor()
        try:
            cur.execute("TRUNCATE TABLE document_embeddings RESTART IDENTITY;")
            self.conn.commit()
            logger.info("Table cleared successfully")
        except Exception as e:
            self.conn.rollback()
            logger.error(f"Failed to clear table: {e}")
            raise
        finally:
            cur.close()
    
    def insert_embeddings(self, records: List[Dict]):
        """
        Bulk insert embedding records.
        
        Args:
            records: List of records to insert
        """
        if not self.conn:
            self.connect()
        
        cur = self.conn.cursor()
        
        try:
            # Prepare data
            values = [
                (
                    r['url'],
                    r['title'],
                    r['content'],
                    r['chunk_text'],
                    r['chunk_index'],
                    r['embedding'],
                    json.dumps(r.get('metadata', {}))
                )
                for r in records
            ]
            
            # Bulk insert
            execute_values(
                cur,
                """
                INSERT INTO document_embeddings 
                (url, title, content, chunk_text, chunk_index, embedding, metadata)
                VALUES %s
                """,
                values
            )
            
            self.conn.commit()
            logger.info(f"Inserted {len(records)} records successfully")
            
        except Exception as e:
            self.conn.rollback()
            logger.error(f"Failed to insert records: {e}")
            raise
        finally:
            cur.close()
    
    def search_similar(
        self, 
        query_embedding: List[float], 
        top_k: int = 3,
        min_similarity: float = 0.2,
        probes: int = 20
    ) -> List[Dict]:
        """
        Search for similar documents using cosine similarity.
        
        Args:
            query_embedding: Query vector
            top_k: Number of results to return
            min_similarity: Minimum similarity threshold (0-1)
            probes: ivfflat probes for ANN recall (higher = better recall, slower)
            
        Returns:
            List of matching documents with similarity scores
        """
        if not self.conn:
            self.connect()
        
        cur = self.conn.cursor()
        
        try:
            # Increase ANN recall for ivfflat so relevant chunks are less likely to be missed.
            normalized_probes = max(1, min(100, probes))
            cur.execute("SET LOCAL ivfflat.probes = %s", (normalized_probes,))

            # Cosine similarity search using pgvector
            cur.execute("""
                SELECT 
                    id,
                    url,
                    title,
                    chunk_text,
                    chunk_index,
                    metadata,
                    1 - (embedding <=> %s::vector) AS similarity
                FROM document_embeddings
                WHERE 1 - (embedding <=> %s::vector) >= %s
                ORDER BY embedding <=> %s::vector
                LIMIT %s
            """, (query_embedding, query_embedding, min_similarity, query_embedding, top_k))
            
            results = []
            for row in cur.fetchall():
                results.append({
                    'id': row[0],
                    'url': row[1],
                    'title': row[2],
                    'chunk_text': row[3],
                    'chunk_index': row[4],
                    'metadata': row[5],
                    'similarity': float(row[6])
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            raise
        finally:
            cur.close()
    
    def get_stats(self) -> Dict:
        """Get database statistics."""
        if not self.conn:
            self.connect()
        
        cur = self.conn.cursor()
        
        try:
            cur.execute("""
                SELECT 
                    COUNT(*) as total_chunks,
                    COUNT(DISTINCT url) as total_documents,
                    AVG(LENGTH(chunk_text)) as avg_chunk_length
                FROM document_embeddings
            """)
            
            row = cur.fetchone()
            return {
                'total_chunks': row[0],
                'total_documents': row[1],
                'avg_chunk_length': int(row[2]) if row[2] else 0
            }
            
        except Exception as e:
            logger.error(f"Failed to get stats: {e}")
            return {}
        finally:
            cur.close()
