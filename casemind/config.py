"""
Configuration Management for CaseMind
======================================

WHY THIS DESIGN:
- Centralized configuration makes the system easier to maintain
- Environment variables keep secrets out of code
- Pydantic Settings provides validation and type safety
- Default values allow the system to work out-of-the-box for development

LEARNING POINT (RAG):
Configuration is critical in RAG systems because:
1. Embedding model choice affects search quality
2. Chunk sizes affect retrieval precision
3. Token limits affect how much context you can pass to the LLM
"""

import os
from pathlib import Path
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    Usage:
        from casemind.config import settings
        print(settings.openai_api_key)
    """
    
    # ===================
    # API Keys
    # ===================
    gemini_api_key: str = Field(
        default="",
        description="Google Gemini API key for embeddings and generation"
    )
    
    # ===================
    # Model Configuration
    # ===================
    # LEARNING POINT: gemini-embedding-001 is Google's embedding model
    # It produces 768-dimensional vectors (smaller than OpenAI's 1536)
    embedding_model: str = Field(
        default="models/gemini-embedding-001",
        description="Gemini embedding model to use"
    )
    
    # LEARNING POINT: Embedding dimension matters for FAISS index size
    # gemini-embedding-001: 3072 dimensions
    # Smaller dimension = faster search, less storage
    embedding_dimension: int = Field(
        default=3072,
        description="Dimension of embedding vectors"
    )
    
    generation_model: str = Field(
        default="gemini-2.0-flash",
        description="Gemini model for text generation"
    )
    
    # ===================
    # Path Configuration
    # ===================
    project_root: Path = Field(
        default_factory=lambda: Path(__file__).parent.parent,
        description="Root directory of the project"
    )
    
    raw_data_path: str = Field(
        default="data/raw",
        description="Directory containing raw JSON case files"
    )
    
    processed_data_path: str = Field(
        default="data/processed",
        description="Directory for normalized case data"
    )
    
    index_path: str = Field(
        default="data/indices",
        description="Directory for FAISS indices"
    )
    
    # ===================
    # Processing Configuration
    # ===================
    # LEARNING POINT: Batch size affects memory usage and API rate limits
    batch_size: int = Field(
        default=100,
        description="Number of cases to process in one batch"
    )
    
    # LEARNING POINT: Chunk size is CRITICAL in RAG
    # Too small = lose context, too large = dilute relevance
    # 500 tokens ≈ 375 words, good for legal paragraphs
    max_tokens_per_chunk: int = Field(
        default=500,
        description="Maximum tokens per text chunk for embedding"
    )
    
    # LEARNING POINT: Overlap helps maintain context across chunk boundaries
    chunk_overlap_tokens: int = Field(
        default=50,
        description="Token overlap between consecutive chunks"
    )
    
    # ===================
    # Search Configuration
    # ===================
    # LEARNING POINT: top_k affects recall vs precision tradeoff
    # Higher k = more candidates but potentially less relevant
    default_top_k: int = Field(
        default=10,
        description="Default number of results to return from vector search"
    )
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"  # Ignore extra env variables
    
    # ===================
    # Computed Properties
    # ===================
    @property
    def raw_data_dir(self) -> Path:
        """Full path to raw data directory."""
        return self.project_root / self.raw_data_path
    
    @property
    def processed_data_dir(self) -> Path:
        """Full path to processed data directory."""
        return self.project_root / self.processed_data_path
    
    @property
    def index_dir(self) -> Path:
        """Full path to index directory."""
        return self.project_root / self.index_path
    
    def ensure_directories(self) -> None:
        """Create all required directories if they don't exist."""
        self.raw_data_dir.mkdir(parents=True, exist_ok=True)
        self.processed_data_dir.mkdir(parents=True, exist_ok=True)
        self.index_dir.mkdir(parents=True, exist_ok=True)


# Global settings instance - import this in other modules
# Usage: from casemind.config import settings
settings = Settings()

