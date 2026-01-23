"""
Legal Document Drafting Module for CaseMind
=============================================

This module provides first-draft legal document generation.

IMPORTANT DESIGN NOTE:
This feature does NOT use the case database. It generates drafts
ONLY from user-provided content (facts, uploaded documents).

LEARNING POINT (RAG - Document Generation):
This is a different RAG pattern:
1. User provides their own content (facts, previous documents)
2. System retrieves relevant sections from USER content
3. LLM generates draft based on user content + template

Why separate from research:
- Research: Find cases from OUR database
- Drafting: Generate from USER's facts
- Mixing them would create legal liability issues
"""

from casemind.drafting.rag_pipeline import DraftingPipeline
from casemind.drafting.templates import DocumentTemplate, get_template

__all__ = [
    "DraftingPipeline",
    "DocumentTemplate",
    "get_template",
]

