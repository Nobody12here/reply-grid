"""
Configuration for vector database.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class VectorDBConfig:
    """Configuration for vector database connection and settings."""
    
    # PostgreSQL connection
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "replygrid"
    db_user: str = "postgres"
    db_password: str = ""
    
    # Embedding model
    model_name: str = "all-MiniLM-L6-v2"
    
    # Chunking settings
    chunk_size: int = 500
    chunk_overlap: int = 50
    
    # Search settings
    default_top_k: int = 3
    
    @property
    def connection_string(self) -> str:
        """Get PostgreSQL connection string."""
        return f"postgresql://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"
    
    def to_dict(self) -> dict:
        """Convert to dictionary for psycopg2."""
        return {
            'host': self.db_host,
            'port': self.db_port,
            'database': self.db_name,
            'user': self.db_user,
            'password': self.db_password
        }
