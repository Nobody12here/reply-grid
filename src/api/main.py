"""
FastAPI application for ReplyGrid semantic search API.
"""

import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

from vectordb.config import VectorDBConfig
from vectordb.search import VectorSearch
from .models import (
    SearchRequest, 
    SearchResponse, 
    DocumentResult,
    HealthResponse,
    StatsResponse
)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global searcher instance
searcher: VectorSearch = None
config: VectorDBConfig = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager for FastAPI app."""
    global searcher, config
    
    # Startup
    logger.info("Starting ReplyGrid API...")
    
    # Load configuration from environment or use defaults
    config = VectorDBConfig(
        db_host=os.getenv("DB_HOST", "localhost"),
        db_port=int(os.getenv("DB_PORT", "5432")),
        db_name=os.getenv("DB_NAME", "replygrid"),
        db_user=os.getenv("DB_USER", "postgres"),
        db_password=os.getenv("DB_PASSWORD", "admin"),
        model_name=os.getenv("MODEL_NAME", "all-MiniLM-L6-v2"),
        default_top_k=int(os.getenv("DEFAULT_TOP_K", "3"))
    )
    
    # Initialize searcher
    try:
        searcher = VectorSearch(config)
        logger.info("Vector search initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize vector search: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down ReplyGrid API...")
    if searcher:
        searcher.close()


# Create FastAPI app
app = FastAPI(
    title="ReplyGrid API",
    description="Semantic search API for customer support knowledge base",
    version="0.1.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint."""
    return {
        "message": "Welcome to ReplyGrid API",
        "version": "0.1.0",
        "docs": "/docs"
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint."""
    try:
        # Check database connection
        stats = searcher.db.get_stats()
        db_connected = stats.get('total_chunks', 0) >= 0
        
        return HealthResponse(
            status="healthy" if db_connected else "unhealthy",
            version="0.1.0",
            model=config.model_name,
            database_connected=db_connected
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Service unhealthy: {str(e)}"
        )


@app.get("/stats", response_model=StatsResponse, tags=["Stats"])
async def get_stats():
    """Get database statistics."""
    try:
        stats = searcher.db.get_stats()
        
        return StatsResponse(
            total_documents=stats.get('total_documents', 0),
            total_chunks=stats.get('total_chunks', 0),
            avg_chunk_length=stats.get('avg_chunk_length', 0),
            embedding_dimension=searcher.model.get_sentence_embedding_dimension(),
            model_name=config.model_name
        )
    except Exception as e:
        logger.error(f"Failed to get stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve stats: {str(e)}"
        )


@app.post("/search", response_model=SearchResponse, tags=["Search"])
async def search(request: SearchRequest):
    """
    Semantic search endpoint.
    
    Search for relevant documents based on a natural language query.
    """
    try:
        logger.info(f"Search query: {request.query}")
        
        # Perform search
        results = searcher.search(
            query=request.query,
            top_k=request.top_k,
            min_similarity=request.min_similarity
        )
        
        # Convert to response model
        document_results = [
            DocumentResult(
                url=r['url'],
                title=r['title'],
                chunk_text=r['chunk_text'],
                chunk_index=r['chunk_index'],
                similarity=r['similarity'],
                metadata=r.get('metadata')
            )
            for r in results
        ]
        
        return SearchResponse(
            query=request.query,
            results=document_results,
            total_results=len(document_results)
        )
        
    except Exception as e:
        logger.error(f"Search failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Search failed: {str(e)}"
        )


@app.get("/search", response_model=SearchResponse, tags=["Search"])
async def search_get(
    q: str,
    top_k: int = 3,
    min_similarity: float = 0.2
):
    """
    Semantic search endpoint (GET method).
    
    Alternative endpoint using GET method for simple queries.
    """
    request = SearchRequest(
        query=q,
        top_k=top_k,
        min_similarity=min_similarity
    )
    return await search(request)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
