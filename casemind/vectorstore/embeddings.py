"""
Embedding Generation for CaseMind
==================================

This module handles converting text into vector embeddings using OpenAI's API.

LEARNING POINT (RAG - Embeddings):
Embeddings are numerical representations of text that capture semantic meaning.
Similar texts have similar embeddings (close in vector space).

Key concepts:
1. EMBEDDING MODEL: The AI model that converts text to vectors
2. DIMENSION: Size of the vector (1536 for text-embedding-3-small)
3. BATCH EMBEDDING: Processing multiple texts at once (faster, cheaper)
4. NORMALIZATION: Ensuring vectors have unit length for cosine similarity

WHY text-embedding-3-small:
- Good balance of quality and cost
- 1536 dimensions (reasonable storage)
- Supports up to 8191 tokens
- ~$0.02 per 1M tokens
"""

import logging
from typing import List, Optional
import numpy as np

from openai import OpenAI

from casemind.config import settings

logger = logging.getLogger(__name__)


class EmbeddingGenerator:
    """
    Generate embeddings using OpenAI's API.
    
    LEARNING POINT:
    This class is intentionally simple. In production, you might add:
    - Caching (don't re-embed the same text)
    - Rate limiting (respect API limits)
    - Fallback models
    - Local model option (e.g., sentence-transformers)
    
    USAGE:
        generator = EmbeddingGenerator()
        
        # Single text
        embedding = generator.embed_text("Hello world")
        
        # Batch
        embeddings = generator.embed_batch(["text1", "text2", "text3"])
    """
    
    def __init__(
        self,
        api_key: str = None,
        model: str = None,
        dimension: int = None
    ):
        """
        Initialize the embedding generator.
        
        Args:
            api_key: OpenAI API key (default from settings)
            model: Embedding model name (default from settings)
            dimension: Embedding dimension (default from settings)
        """
        self.api_key = api_key or settings.openai_api_key
        self.model = model or settings.embedding_model
        self.dimension = dimension or settings.embedding_dimension
        
        # Initialize OpenAI client
        if self.api_key:
            self.client = OpenAI(api_key=self.api_key)
        else:
            self.client = None
            logger.warning("No OpenAI API key configured. Embeddings will use dummy vectors.")
    
    def embed_text(self, text: str) -> np.ndarray:
        """
        Generate embedding for a single text.
        
        LEARNING POINT:
        For single texts, this is straightforward. But be aware:
        - Empty text returns zero vector (could cause issues)
        - Very long text should be truncated or chunked
        - API calls have latency (~100-500ms)
        
        Args:
            text: Text to embed
            
        Returns:
            Numpy array of shape (dimension,)
        """
        if not text or not text.strip():
            logger.warning("Empty text provided, returning zero vector")
            return np.zeros(self.dimension, dtype=np.float32)
        
        # If no API key, return dummy embedding (for testing)
        if not self.client:
            return self._dummy_embedding(text)
        
        try:
            response = self.client.embeddings.create(
                model=self.model,
                input=text,
            )
            embedding = response.data[0].embedding
            return np.array(embedding, dtype=np.float32)
            
        except Exception as e:
            logger.error(f"Embedding generation failed: {e}")
            raise
    
    def embed_batch(
        self,
        texts: List[str],
        batch_size: int = 100
    ) -> np.ndarray:
        """
        Generate embeddings for multiple texts.
        
        LEARNING POINT (RAG - Batch Processing):
        Batch embedding is MUCH faster than one-by-one:
        - Single API call instead of many
        - Better rate limit utilization
        - OpenAI supports up to 2048 texts per batch
        
        We use batch_size=100 by default for safety.
        
        Args:
            texts: List of texts to embed
            batch_size: Number of texts per API call
            
        Returns:
            Numpy array of shape (len(texts), dimension)
        """
        if not texts:
            return np.zeros((0, self.dimension), dtype=np.float32)
        
        # If no API key, return dummy embeddings
        if not self.client:
            return np.array([self._dummy_embedding(t) for t in texts], dtype=np.float32)
        
        all_embeddings = []
        
        # Process in batches
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            
            # Filter empty texts (OpenAI API doesn't like them)
            batch_cleaned = []
            empty_indices = []
            
            for idx, text in enumerate(batch):
                if text and text.strip():
                    batch_cleaned.append(text)
                else:
                    empty_indices.append(idx)
            
            try:
                if batch_cleaned:
                    response = self.client.embeddings.create(
                        model=self.model,
                        input=batch_cleaned,
                    )
                    
                    batch_embeddings = [item.embedding for item in response.data]
                else:
                    batch_embeddings = []
                
                # Re-insert zero vectors for empty texts
                result = []
                clean_idx = 0
                for idx in range(len(batch)):
                    if idx in empty_indices:
                        result.append(np.zeros(self.dimension))
                    else:
                        result.append(batch_embeddings[clean_idx])
                        clean_idx += 1
                
                all_embeddings.extend(result)
                
            except Exception as e:
                logger.error(f"Batch embedding failed: {e}")
                raise
        
        return np.array(all_embeddings, dtype=np.float32)
    
    def embed_query(self, query: str) -> np.ndarray:
        """
        Generate embedding for a search query.
        
        LEARNING POINT:
        Some embedding models use different processing for queries vs documents.
        OpenAI's models don't distinguish, but we keep this method separate
        in case we switch to a model that does (e.g., E5 models).
        
        Args:
            query: Search query
            
        Returns:
            Query embedding vector
        """
        return self.embed_text(query)
    
    def _dummy_embedding(self, text: str) -> np.ndarray:
        """
        Generate a deterministic dummy embedding for testing.
        
        LEARNING POINT:
        This allows testing without an API key. The embeddings aren't
        meaningful but are deterministic (same text = same embedding).
        """
        # Use hash of text to generate deterministic "embedding"
        import hashlib
        hash_bytes = hashlib.sha256(text.encode()).digest()
        
        # Expand hash to embedding dimension
        np.random.seed(int.from_bytes(hash_bytes[:4], 'big'))
        embedding = np.random.randn(self.dimension).astype(np.float32)
        
        # Normalize to unit length
        embedding = embedding / np.linalg.norm(embedding)
        
        return embedding


# Convenience function
def embed_texts(texts: List[str]) -> np.ndarray:
    """
    Embed texts using default settings.
    
    USAGE:
        from casemind.vectorstore.embeddings import embed_texts
        
        embeddings = embed_texts(["Hello", "World"])
    """
    generator = EmbeddingGenerator()
    return generator.embed_batch(texts)

