"""
Build Vector Database

This script builds the vector database from scraped content.
Run this after scraping to populate the database with embeddings.
"""

import logging
from pathlib import Path
from vectordb.config import VectorDBConfig
from vectordb.builder import VectorDatabaseBuilder

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def main():
    """Build vector database from scraped content."""
    print("\n" + "="*60)
    print("REPLYGRID VECTOR DATABASE BUILDER")
    print("="*60 + "\n")
    
    # Configuration
    config = VectorDBConfig(
        db_host="localhost",
        db_port=5432,
        db_name="replygrid",
        db_user="postgres",
        db_password="admin",  # Set your password here or use environment variable
        model_name="all-MiniLM-L6-v2",
        chunk_size=500,
        chunk_overlap=50
    )
    
    print(f"Database: {config.db_name}")
    print(f"Model: {config.model_name}")
    print(f"Chunk size: {config.chunk_size} chars")
    print(f"Chunk overlap: {config.chunk_overlap} chars\n")
    
    # Path to scraped data
    json_file = Path("src/scraper/output/all_content.json")
    
    if not json_file.exists():
        logger.error(f"Input file not found: {json_file}")
        logger.error("Please run the scraper first to generate content.")
        return
    
    # Create builder
    builder = VectorDatabaseBuilder(config)
    
    # Build database
    try:
        # Ask if user wants to clear existing data
        response = input("Clear existing data? (y/n): ").strip().lower()
        clear_existing = response == 'y'
        
        builder.build_from_json(json_file, clear_existing=clear_existing)
        
        print("\n✅ Vector database built successfully!")
        print(f"\nYou can now:")
        print(f"  1. Test search: python test_search.py")
        print(f"  2. Start API: python -m uvicorn api.main:app --reload")
        
    except Exception as e:
        logger.error(f"Failed to build database: {e}", exc_info=True)
        print("\n❌ Build failed. Check logs above.")


if __name__ == "__main__":
    main()
