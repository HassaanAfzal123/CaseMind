"""
Case Search for Legal Research
===============================

This module implements semantic search for Pakistani court cases.

LEARNING POINT (RAG - Search):
Search is the R in RAG (Retrieval). Here's the flow:

User Query: "cases about land disputes in Lahore High Court"
    ↓
[1] Query Analysis: Identify intent and filters
    ↓
[2] Embedding: Convert query to vector
    ↓
[3] FAISS Search: Find similar case vectors
    ↓
[4] Post-filter: Apply metadata filters
    ↓
[5] Rank & Return: Sort by relevance

HYBRID SEARCH:
For better results, we combine:
- Vector similarity (semantic matching)
- Metadata filtering (exact matching)
- Keyword matching (optional, for legal citations)
"""

import logging
from typing import List, Dict, Any, Optional

from casemind.config import settings
from casemind.data.models import CaseSearchResult
from casemind.vectorstore.embeddings import EmbeddingGenerator
from casemind.vectorstore.faiss_store import FAISSStore

logger = logging.getLogger(__name__)


class CaseSearcher:
    """
    Semantic search for legal cases.
    
    USAGE:
        searcher = CaseSearcher.from_index("cases_index")
        
        # Simple search
        results = searcher.search("land dispute Lahore")
        
        # Search with filters
        results = searcher.search(
            "constitutional petition",
            filters={"court_type": "Supreme Court", "year": {"min": 2015}}
        )
    """
    
    def __init__(self, store: FAISSStore, embedder: EmbeddingGenerator = None):
        """
        Initialize the searcher.
        
        Args:
            store: FAISS store with case embeddings
            embedder: Embedding generator (creates one if not provided)
        """
        self.store = store
        self.embedder = embedder or EmbeddingGenerator()
    
    @classmethod
    def from_index(cls, index_name: str) -> "CaseSearcher":
        """
        Create searcher from a saved index.
        
        Args:
            index_name: Name of the saved FAISS index
            
        Returns:
            CaseSearcher instance
        """
        store = FAISSStore.load(index_name)
        return cls(store)
    
    def search(
        self,
        query: str,
        top_k: int = None,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[CaseSearchResult]:
        """
        Search for relevant cases.
        
        LEARNING POINT:
        The search process:
        1. Embed the query (same model as documents)
        2. Find similar vectors in FAISS
        3. Apply metadata filters
        4. Return ranked results
        
        Args:
            query: Natural language search query
            top_k: Number of results to return (default from settings)
            filters: Metadata filters, e.g.:
                - {"court": "Lahore High Court"}
                - {"year": {"min": 2010, "max": 2020}}
                - {"matter": "Constitutional"}
                
        Returns:
            List of CaseSearchResult objects, sorted by relevance
        """
        top_k = top_k or settings.default_top_k
        
        logger.info(f"Searching for: '{query}' (top_k={top_k}, filters={filters})")
        
        # Step 1: Generate query embedding
        query_embedding = self.embedder.embed_query(query)
        
        # Step 2: Search FAISS index
        results = self.store.search(
            query_embedding=query_embedding,
            top_k=top_k,
            filters=filters
        )
        
        logger.info(f"Found {len(results)} results")
        return results
    
    def search_by_citation(self, citation: str) -> Optional[CaseSearchResult]:
        """
        Find a case by its legal citation.
        
        LEARNING POINT:
        Citation search is different from semantic search:
        - It's an exact match (or fuzzy match) on metadata
        - Users often know the citation they want
        - Fast because we search metadata, not vectors
        
        Args:
            citation: Legal citation (e.g., "PLD 2020 SC 1")
            
        Returns:
            CaseSearchResult if found, None otherwise
        """
        # Normalize citation
        citation_normalized = citation.strip().upper()
        
        for chunk_id, data in self.store.metadata_store.items():
            case_citation = data.get('metadata', {}).get('citation', '')
            if case_citation and citation_normalized in case_citation.upper():
                from casemind.data.models import CaseMetadata
                return CaseSearchResult(
                    case_id=data['case_id'],
                    chunk_id=data['chunk_id'],
                    title=data['display_title'],
                    snippet=data['display_snippet'],
                    score=1.0,  # Exact match
                    metadata=CaseMetadata(**data['metadata']),
                    full_text=data['searchable_text'],
                )
        
        return None
    
    def get_similar_cases(
        self,
        case_id: str,
        top_k: int = 5
    ) -> List[CaseSearchResult]:
        """
        Find cases similar to a given case.
        
        LEARNING POINT:
        "More like this" is a common feature in legal research.
        We use the case's embedding to find similar cases.
        
        Args:
            case_id: ID of the source case
            top_k: Number of similar cases to return
            
        Returns:
            List of similar cases (excluding the source)
        """
        # Get the case's embedding
        chunks = self.store.get_case_by_id(case_id)
        if not chunks:
            logger.warning(f"Case not found: {case_id}")
            return []
        
        # Use the first chunk for similarity
        chunk_id = chunks[0]['chunk_id']
        int_id = self.store.chunk_to_id.get(chunk_id)
        
        if int_id is None:
            return []
        
        # Reconstruct the embedding from FAISS
        # FAISS doesn't store the original vectors, so we'd need to
        # re-embed or store embeddings separately. For now, use text.
        query_text = chunks[0]['searchable_text']
        query_embedding = self.embedder.embed_query(query_text)
        
        # Search, getting extra results to filter out source
        results = self.store.search(query_embedding, top_k=top_k + 5)
        
        # Filter out the source case
        similar = [r for r in results if r.case_id != case_id]
        
        return similar[:top_k]


# Convenience function
def search_cases(
    query: str,
    index_name: str = "cases_index",
    top_k: int = 10,
    filters: Dict[str, Any] = None
) -> List[CaseSearchResult]:
    """
    Quick search function.
    
    USAGE:
        from casemind.research.search import search_cases
        
        results = search_cases("constitutional petition writ", top_k=5)
        for result in results:
            print(f"{result.title} (score: {result.score:.3f})")
    """
    searcher = CaseSearcher.from_index(index_name)
    return searcher.search(query, top_k=top_k, filters=filters)

