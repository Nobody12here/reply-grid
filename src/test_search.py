"""
Test Vector Search

Test the vector database search functionality.
"""

import logging
from vectordb.config import VectorDBConfig
from vectordb.search import VectorSearch

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def main():
    """Test vector search with sample queries."""
    print("\n" + "="*60)
    print("REPLYGRID VECTOR SEARCH TEST")
    print("="*60 + "\n")
    
    # Configuration
    config = VectorDBConfig(
        db_host="localhost",
        db_port=5432,
        db_name="replygrid",
        db_user="postgres",
        db_password="",  # Set your password
        model_name="all-MiniLM-L6-v2"
    )
    
    # Sample queries
    test_queries = [
        "What is the fee structure for Computer Science?",
        "Tell me about admission requirements",
        "What programs does CUST offer?",
        "How do I apply for scholarships?",
        "What are the accreditations?"
    ]
    
    # Initialize searcher
    try:
        with VectorSearch(config) as searcher:
            # Get database stats
            stats = searcher.db.get_stats()
            print(f"Database Stats:")
            print(f"  Total documents: {stats['total_documents']}")
            print(f"  Total chunks: {stats['total_chunks']}")
            print(f"  Avg chunk length: {stats['avg_chunk_length']} chars\n")
            
            # Test each query
            for i, query in enumerate(test_queries, 1):
                print(f"\n{'='*60}")
                print(f"Query {i}: {query}")
                print('='*60)
                
                results = searcher.search(query, top_k=3)
                
                if not results:
                    print("  No results found.")
                    continue
                
                for j, result in enumerate(results, 1):
                    print(f"\n  Result {j}:")
                    print(f"    Similarity: {result['similarity']:.4f}")
                    print(f"    Title: {result['title']}")
                    print(f"    URL: {result['url']}")
                    print(f"    Text: {result['chunk_text'][:150]}...")
            
            print("\n" + "="*60)
            print("✅ Search test completed!")
            print("="*60 + "\n")
            
    except Exception as e:
        logger.error(f"Search test failed: {e}", exc_info=True)
        print("\n❌ Test failed. Check logs above.")


def interactive_search():
    """Interactive search mode."""
    config = VectorDBConfig(
        db_host="localhost",
        db_port=5432,
        db_name="replygrid",
        db_user="postgres",
        db_password=""
    )
    
    print("\n" + "="*60)
    print("INTERACTIVE SEARCH MODE")
    print("Type 'exit' to quit")
    print("="*60 + "\n")
    
    with VectorSearch(config) as searcher:
        while True:
            query = input("\nEnter your question: ").strip()
            
            if query.lower() in ['exit', 'quit', 'q']:
                print("Goodbye!")
                break
            
            if not query:
                continue
            
            try:
                results = searcher.search(query, top_k=3)
                
                print(f"\n{'='*60}")
                for i, result in enumerate(results, 1):
                    print(f"\nResult {i} (Similarity: {result['similarity']:.3f}):")
                    print(f"Title: {result['title']}")
                    print(f"URL: {result['url']}")
                    print(f"Text: {result['chunk_text'][:200]}...")
                print('='*60)
                
            except Exception as e:
                print(f"❌ Search failed: {e}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == '--interactive':
        interactive_search()
    else:
        main()
