"""
CaseMind FastAPI Backend
=========================

This API exposes CaseMind functionality for the MERN frontend.

Run with:
    uvicorn api.main:app --reload --port 8000

Endpoints:
    GET  /health              - Health check
    POST /api/search          - Search cases
    POST /api/summarize       - Summarize a case
    POST /api/draft           - Generate document draft
    GET  /api/templates       - List document templates
"""

import sys
from pathlib import Path
from typing import Optional, List, Dict, Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from casemind.config import settings
from casemind.research.search import CaseSearcher
from casemind.research.summarizer import CaseSummarizer
from casemind.drafting.rag_pipeline import DraftingPipeline
from casemind.drafting.templates import DocumentType, list_templates

# Initialize FastAPI
app = FastAPI(
    title="CaseMind API",
    description="AI-Assisted Pakistani Legal Research System",
    version="0.1.0"
)

# CORS - Allow React frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances (lazy loaded)
_searcher: Optional[CaseSearcher] = None
_summarizer: Optional[CaseSummarizer] = None
_pipeline: Optional[DraftingPipeline] = None


def get_searcher() -> CaseSearcher:
    """Lazy load the searcher."""
    global _searcher
    if _searcher is None:
        try:
            _searcher = CaseSearcher.from_index("demo_index")
        except FileNotFoundError:
            raise HTTPException(
                status_code=503,
                detail="Case index not found. Run ingestion first."
            )
    return _searcher


def get_summarizer() -> CaseSummarizer:
    """Lazy load the summarizer."""
    global _summarizer
    if _summarizer is None:
        _summarizer = CaseSummarizer()
    return _summarizer


def get_pipeline() -> DraftingPipeline:
    """Lazy load the drafting pipeline."""
    global _pipeline
    if _pipeline is None:
        _pipeline = DraftingPipeline()
    return _pipeline


# ============================================
# Request/Response Models
# ============================================

class SearchRequest(BaseModel):
    query: str
    top_k: int = 10
    filters: Optional[Dict[str, Any]] = None


class SearchResultItem(BaseModel):
    case_id: str
    chunk_id: str
    title: str
    snippet: str
    score: float
    court: Optional[str]
    year: Optional[int]
    matter: Optional[str]
    citation: Optional[str]
    full_text: Optional[str] = None


class SearchResponse(BaseModel):
    results: List[SearchResultItem]
    total: int


class SummarizeRequest(BaseModel):
    text: str
    title: Optional[str] = "Case"
    length: str = "medium"  # short, medium, long


class SummarizeResponse(BaseModel):
    summary: str


class DraftRequest(BaseModel):
    document_type: str  # writ_petition, legal_notice, affidavit
    facts: str
    details: Optional[Dict[str, str]] = None


class DraftResponse(BaseModel):
    draft: str
    document_type: str


class TemplateInfo(BaseModel):
    type: str
    title: str
    description: str


# ============================================
# Endpoints
# ============================================

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "api_configured": bool(settings.gemini_api_key),
    }


@app.get("/api/index-status")
async def index_status():
    """Check if the case index is loaded."""
    try:
        searcher = get_searcher()
        return {
            "loaded": True,
            "vector_count": searcher.store.size,
        }
    except HTTPException:
        return {
            "loaded": False,
            "vector_count": 0,
        }


@app.post("/api/search", response_model=SearchResponse)
async def search_cases(request: SearchRequest):
    """
    Search for relevant cases.
    
    Request body:
    {
        "query": "right to fair trial",
        "top_k": 10,
        "filters": {"court": "Supreme Court of Pakistan", "year": {"min": 2015}}
    }
    """
    searcher = get_searcher()
    
    try:
        results = searcher.search(
            query=request.query,
            top_k=request.top_k,
            filters=request.filters
        )
        
        items = []
        for r in results:
            items.append(SearchResultItem(
                case_id=r.case_id,
                chunk_id=r.chunk_id,
                title=r.title,
                snippet=r.snippet,
                score=r.score,
                court=r.metadata.court,
                year=r.metadata.year,
                matter=r.metadata.matter,
                citation=r.metadata.citation,
                full_text=r.full_text,
            ))
        
        return SearchResponse(results=items, total=len(items))
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/summarize", response_model=SummarizeResponse)
async def summarize_case(request: SummarizeRequest):
    """
    Summarize case text.
    
    Request body:
    {
        "text": "Full case text here...",
        "title": "Case Title",
        "length": "medium"
    }
    """
    summarizer = get_summarizer()
    
    try:
        # Create a minimal search result for summarization
        from casemind.data.models import CaseSearchResult, CaseMetadata
        
        result = CaseSearchResult(
            case_id="temp",
            chunk_id="temp",
            title=request.title,
            snippet=request.text[:200],
            score=1.0,
            metadata=CaseMetadata(case_id="temp"),
            full_text=request.text,
        )
        
        summary = summarizer.summarize_result(result)
        return SummarizeResponse(summary=summary)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/templates", response_model=List[TemplateInfo])
async def get_templates():
    """Get list of available document templates."""
    templates = list_templates()
    return [TemplateInfo(**t) for t in templates]


@app.post("/api/draft", response_model=DraftResponse)
async def generate_draft(request: DraftRequest):
    """
    Generate a document draft.
    
    Request body:
    {
        "document_type": "legal_notice",
        "facts": "My client sold goods worth Rs. 500,000...",
        "details": {
            "client_name": "Muhammad Hassan",
            "recipient_name": "XYZ Company"
        }
    }
    """
    pipeline = get_pipeline()
    
    # Map string to enum
    try:
        doc_type = DocumentType(request.document_type)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid document type. Valid types: {[t.value for t in DocumentType]}"
        )
    
    try:
        draft = pipeline.generate(
            document_type=doc_type,
            user_content=request.facts,
            additional_context=request.details,
        )
        
        return DraftResponse(draft=draft, document_type=request.document_type)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# Run with: uvicorn api.main:app --reload
# ============================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

