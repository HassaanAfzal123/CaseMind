"""
Legal Research Module for CaseMind
===================================

This module provides:
- Semantic search over Pakistani case law
- Metadata-based filtering
- Case summarization

LEARNING POINT (RAG - Research Feature):
Legal research is a classic RAG use case:
1. User describes what they're looking for (natural language)
2. System finds relevant cases (vector similarity)
3. System presents results with context (augmented response)

The key insight: legal research is about finding RELEVANT precedents,
not about generating new content. The AI helps with RETRIEVAL.
"""

from casemind.research.search import CaseSearcher
from casemind.research.summarizer import CaseSummarizer

__all__ = [
    "CaseSearcher",
    "CaseSummarizer",
]

