"""
Embedding Generation for CaseMind (Gemini Version)
====================================================

This module handles converting text into vector embeddings using Google's Gemini API.

LEARNING POINT (RAG - Embeddings):
Embeddings are numerical representations of text that capture semantic meaning.
Similar texts have similar embeddings (close in vector space).

Key concepts:
1. EMBEDDING MODEL: The AI model that converts text to vectors
2. DIMENSION: Size of the vector (768 for text-embedding-004)
3. BATCH EMBEDDING: Processing multiple texts at once (faster, cheaper)
4. NORMALIZATION: Ensuring vectors have unit length for cosine similarity

WHY text-embedding-004:
- Google's latest embedding model
- 768 dimensions (efficient storage)
- Good quality for semantic search
- Free tier available
"""

import logging
from typing import List, Optional
import numpy as np

try:
    from google import genai
    from google.genai import types
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False

from casemind.config import settings

logger = logging.getLogger(__name__)


class EmbeddingGenerator:
    """
    Generate embeddings using Google's Gemini API.
    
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
            api_key: Gemini API key (default from settings)
            model: Embedding model name (default from settings)
            dimension: Embedding dimension (default from settings)
        """
        self.api_key = api_key or settings.gemini_api_key
        self.model = model or settings.embedding_model
        self.dimension = dimension or settings.embedding_dimension
        
        # Initialize Gemini client
        self.client = None
        if self.api_key and GENAI_AVAILABLE:
            try:
                self.client = genai.Client(api_key=self.api_key)
                logger.info(f"Gemini API configured with model: {self.model}")
            except Exception as e:
                logger.warning(f"Failed to configure Gemini: {e}")
        else:
            if not GENAI_AVAILABLE:
                logger.warning("google-genai not installed. Run: pip install google-genai")
            else:
                logger.warning("No Gemini API key configured. Embeddings will use dummy vectors.")
    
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
            # Gemini embedding API (new google-genai package)
            result = self.client.models.embed_content(
                model=self.model,
                contents=text,
                config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT")
            )
            embedding = result.embeddings[0].values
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
        - Fewer API calls
        - Better rate limit utilization
        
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
            
            try:
                # Process each text in batch
                batch_embeddings = []
                for text in batch:
                    if text and text.strip():
                        result = self.client.models.embed_content(
                            model=self.model,
                            contents=text,
                            config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT")
                        )
                        batch_embeddings.append(result.embeddings[0].values)
                    else:
                        batch_embeddings.append(np.zeros(self.dimension).tolist())
                
                all_embeddings.extend(batch_embeddings)
                
            except Exception as e:
                logger.error(f"Batch embedding failed: {e}")
                raise
        
        return np.array(all_embeddings, dtype=np.float32)
    
    def embed_query(self, query: str) -> np.ndarray:
        """
        Generate embedding for a search query.
        
        LEARNING POINT:
        Gemini uses different task_types for queries vs documents:
        - RETRIEVAL_QUERY: for search queries
        - RETRIEVAL_DOCUMENT: for documents being searched
        
        Args:
            query: Search query
            
        Returns:
            Query embedding vector
        """
        if not query or not query.strip():
            return np.zeros(self.dimension, dtype=np.float32)
        
        if not self.client:
            return self._dummy_embedding(query)
        
        try:
            result = self.client.models.embed_content(
                model=self.model,
                contents=query,
                config=types.EmbedContentConfig(task_type="RETRIEVAL_QUERY")
            )
            embedding = result.embeddings[0].values
            return np.array(embedding, dtype=np.float32)
            
        except Exception as e:
            logger.error(f"Query embedding failed: {e}")
            raise
    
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
