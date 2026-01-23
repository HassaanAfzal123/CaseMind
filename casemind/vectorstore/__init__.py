"""
Vector Store Layer for CaseMind
================================

This module handles:
- Embedding generation (text → vectors)
- FAISS index management
- Vector similarity search

LEARNING POINT (RAG - Vector Store):
The vector store is the HEART of a RAG system. It:
1. Stores document embeddings
2. Enables fast similarity search
3. Returns relevant documents for a query

FAISS (Facebook AI Similarity Search):
- Extremely fast for similarity search
- Supports billions of vectors
- Multiple index types for different tradeoffs
- We use IndexFlatIP (Inner Product) for exact search
"""

from casemind.vectorstore.embeddings import EmbeddingGenerator
from casemind.vectorstore.faiss_store import FAISSStore

__all__ = [
    "EmbeddingGenerator",
    "FAISSStore",
]

