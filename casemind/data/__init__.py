"""
Data Layer for CaseMind
========================

This module handles:
- Data models (Pydantic schemas for cases)
- JSON parsing and normalization
- Text preparation for embeddings

LEARNING POINT (RAG):
The data layer is the foundation of any RAG system. Quality here determines:
1. Search accuracy (garbage in = garbage out)
2. Generation quality (clean data = better prompts)
3. System reliability (validated data = fewer runtime errors)
"""

from casemind.data.models import (
    CourtCase,
    CaseMetadata,
    ProcessedCase,
)
from casemind.data.parser import CaseParser
from casemind.data.text_processor import TextProcessor

__all__ = [
    "CourtCase",
    "CaseMetadata", 
    "ProcessedCase",
    "CaseParser",
    "TextProcessor",
]

