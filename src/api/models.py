"""
Pydantic models for API request/response validation.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    """Request model for semantic search."""
    query: str = Field(..., description="Search query", min_length=1)
    top_k: int = Field(3, description="Number of results to return", ge=1, le=10)
    min_similarity: float = Field(0.2, description="Minimum similarity threshold", ge=0.0, le=1.0)


class DocumentResult(BaseModel):
    """Single document result."""
    url: str
    title: str
    chunk_text: str
    chunk_index: int
    similarity: float
    metadata: Optional[dict] = None


class SearchResponse(BaseModel):
    """Response model for semantic search."""
    query: str
    results: List[DocumentResult]
    total_results: int


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    model: str
    database_connected: bool


class StatsResponse(BaseModel):
    """Database statistics response."""
    total_documents: int
    total_chunks: int
    avg_chunk_length: int
    embedding_dimension: int
    model_name: str
