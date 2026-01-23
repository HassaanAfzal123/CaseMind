"""
Data Models for Pakistani Court Cases
======================================

WHY PYDANTIC:
- Automatic validation catches bad data early
- Clear documentation of expected fields
- Easy serialization to/from JSON
- Type hints enable IDE autocomplete and error detection

LEARNING POINT (RAG):
In RAG systems, you need to distinguish between:
1. Raw data (what you receive) - CourtCase
2. Metadata (for filtering) - CaseMetadata  
3. Searchable content (what gets embedded) - ProcessedCase

This separation allows:
- Metadata filtering BEFORE vector search (faster, more precise)
- Clean text for better embeddings
- Original data preservation for display
"""

from datetime import date
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, field_validator
from enum import Enum


class CourtType(str, Enum):
    """
    Pakistani court hierarchy.
    
    LEARNING POINT:
    Enums provide type safety and prevent typos in court names.
    The string inheritance allows JSON serialization.
    """
    SUPREME_COURT = "Supreme Court of Pakistan"
    FEDERAL_SHARIAT = "Federal Shariat Court"
    HIGH_COURT_LAHORE = "Lahore High Court"
    HIGH_COURT_SINDH = "Sindh High Court"
    HIGH_COURT_PESHAWAR = "Peshawar High Court"
    HIGH_COURT_BALOCHISTAN = "Balochistan High Court"
    HIGH_COURT_ISLAMABAD = "Islamabad High Court"
    DISTRICT_COURT = "District Court"
    OTHER = "Other"


class CaseStatus(str, Enum):
    """Case disposition status."""
    DECIDED = "Decided"
    PENDING = "Pending"
    DISPOSED = "Disposed"
    APPEALED = "Appealed"
    UNKNOWN = "Unknown"


class CaseMetadata(BaseModel):
    """
    Filterable metadata for a court case.
    
    LEARNING POINT (RAG):
    Metadata filtering is a PRE-RETRIEVAL step that:
    1. Reduces the search space (faster)
    2. Ensures relevance (only search in matching courts/years)
    3. Improves precision (user wants Lahore HC cases, not all Pakistan)
    
    This is sometimes called "hybrid search" - combining metadata filters
    with vector similarity search.
    """
    
    # Identifiers
    case_id: str = Field(..., description="Unique identifier for the case")
    case_number: Optional[str] = Field(None, description="Official case number (e.g., 'W.P. No. 12345/2020')")
    
    # Court Information
    court: Optional[str] = Field(None, description="Court name")
    court_type: Optional[CourtType] = Field(None, description="Standardized court type")
    bench: Optional[str] = Field(None, description="Judges on the bench")
    
    # Temporal
    year: Optional[int] = Field(None, ge=1947, le=2030, description="Year of judgment")
    decision_date: Optional[date] = Field(None, description="Date of decision")
    
    # Classification
    matter: Optional[str] = Field(None, description="Type of matter (Civil, Criminal, Constitutional, etc.)")
    status: Optional[CaseStatus] = Field(None, description="Case status")
    
    # Parties
    petitioner: Optional[str] = Field(None, description="Petitioner/Plaintiff name")
    respondent: Optional[str] = Field(None, description="Respondent/Defendant name")
    
    # Citation
    citation: Optional[str] = Field(None, description="Legal citation (e.g., 'PLD 2020 SC 1')")
    
    @field_validator('year', mode='before')
    @classmethod
    def parse_year(cls, v: Any) -> Optional[int]:
        """Extract year from various formats."""
        if v is None:
            return None
        if isinstance(v, int):
            return v
        if isinstance(v, str):
            # Try to extract 4-digit year from string
            import re
            match = re.search(r'\b(19|20)\d{2}\b', str(v))
            if match:
                return int(match.group())
        return None


class CourtCase(BaseModel):
    """
    Complete representation of a Pakistani court case.
    
    This model represents the RAW data as received from the JSON files.
    It's flexible enough to handle variations in the source data.
    
    DESIGN DECISION:
    - All fields except case_id are Optional to handle incomplete data
    - We preserve the original data even if some fields are missing
    - Validation happens at parse time, not at search time
    """
    
    # === Required Fields ===
    case_id: str = Field(..., description="Unique identifier (generated if not present)")
    
    # === Core Case Information ===
    title: Optional[str] = Field(None, description="Case title (e.g., 'Muhammad Ali vs. State')")
    case_number: Optional[str] = Field(None, description="Official case number")
    
    # === Court Details ===
    court: Optional[str] = Field(None, description="Court name as in source")
    bench: Optional[str] = Field(None, description="Judge(s) who heard the case")
    
    # === Dates ===
    year: Optional[int] = Field(None, description="Year of judgment")
    decision_date: Optional[str] = Field(None, description="Decision date (various formats)")
    filing_date: Optional[str] = Field(None, description="Filing date if available")
    
    # === Classification ===
    matter: Optional[str] = Field(None, description="Type of legal matter")
    status: Optional[str] = Field(None, description="Case status")
    
    # === Parties ===
    petitioner: Optional[str] = Field(None, description="Petitioner/Appellant")
    respondent: Optional[str] = Field(None, description="Respondent")
    parties: Optional[List[str]] = Field(default_factory=list, description="All parties involved")
    
    # === Content ===
    # LEARNING POINT: judgment_text is what we'll embed for semantic search
    judgment_text: Optional[str] = Field(None, description="Full judgment text")
    headnotes: Optional[str] = Field(None, description="Case headnotes/summary")
    
    # === Legal References ===
    citation: Optional[str] = Field(None, description="Legal citation")
    statutes_cited: Optional[List[str]] = Field(default_factory=list, description="Laws referenced")
    cases_cited: Optional[List[str]] = Field(default_factory=list, description="Precedents cited")
    
    # === Catch-all for unknown fields ===
    # DESIGN DECISION: Store extra fields to avoid data loss
    extra_fields: Dict[str, Any] = Field(default_factory=dict, description="Additional fields from source")
    
    def to_metadata(self) -> CaseMetadata:
        """
        Extract filterable metadata from the full case.
        
        LEARNING POINT:
        This conversion is important because:
        1. Metadata is stored alongside vectors in FAISS
        2. It's used for pre-filtering before vector search
        3. Keeping it lean improves memory efficiency
        """
        return CaseMetadata(
            case_id=self.case_id,
            case_number=self.case_number,
            court=self.court,
            court_type=self._standardize_court_type(),
            bench=self.bench,
            year=self.year,
            matter=self.matter,
            status=self._standardize_status(),
            petitioner=self.petitioner,
            respondent=self.respondent,
            citation=self.citation,
        )
    
    def _standardize_court_type(self) -> Optional[CourtType]:
        """Map raw court name to standardized CourtType."""
        if not self.court:
            return None
        
        court_lower = self.court.lower()
        
        # Simple keyword matching - can be expanded
        mappings = [
            (["supreme court"], CourtType.SUPREME_COURT),
            (["federal shariat", "shariat court"], CourtType.FEDERAL_SHARIAT),
            (["lahore high", "lhc"], CourtType.HIGH_COURT_LAHORE),
            (["sindh high", "shc", "karachi high"], CourtType.HIGH_COURT_SINDH),
            (["peshawar high", "phc"], CourtType.HIGH_COURT_PESHAWAR),
            (["balochistan high", "bhc", "quetta high"], CourtType.HIGH_COURT_BALOCHISTAN),
            (["islamabad high", "ihc"], CourtType.HIGH_COURT_ISLAMABAD),
            (["district"], CourtType.DISTRICT_COURT),
        ]
        
        for keywords, court_type in mappings:
            if any(kw in court_lower for kw in keywords):
                return court_type
        
        return CourtType.OTHER
    
    def _standardize_status(self) -> Optional[CaseStatus]:
        """Map raw status to standardized CaseStatus."""
        if not self.status:
            return None
        
        status_lower = self.status.lower()
        
        if "decided" in status_lower or "judgment" in status_lower:
            return CaseStatus.DECIDED
        elif "pending" in status_lower:
            return CaseStatus.PENDING
        elif "disposed" in status_lower or "dismiss" in status_lower:
            return CaseStatus.DISPOSED
        elif "appeal" in status_lower:
            return CaseStatus.APPEALED
        
        return CaseStatus.UNKNOWN
    
    @property
    def has_judgment_text(self) -> bool:
        """Check if case has substantive judgment text."""
        return bool(self.judgment_text and len(self.judgment_text.strip()) > 100)


class ProcessedCase(BaseModel):
    """
    Case prepared for embedding and indexing.
    
    LEARNING POINT (RAG):
    This is the SEARCHABLE representation of a case. It contains:
    1. searchable_text - What gets converted to a vector embedding
    2. metadata - For filtering and display
    3. chunk_id - Because large cases may be split into multiple chunks
    
    WHY SEPARATE FROM CourtCase:
    - CourtCase preserves raw data
    - ProcessedCase is optimized for search
    - A single CourtCase may produce multiple ProcessedCase objects (chunking)
    """
    
    # Identification
    case_id: str = Field(..., description="Original case ID")
    chunk_id: str = Field(..., description="Unique ID for this chunk (case_id + chunk_index)")
    chunk_index: int = Field(default=0, description="Index of this chunk within the case")
    total_chunks: int = Field(default=1, description="Total chunks for this case")
    
    # Searchable Content
    # LEARNING POINT: This text is what gets embedded into a vector
    # Quality of this text DIRECTLY affects search quality
    searchable_text: str = Field(..., description="Text to be embedded for vector search")
    
    # Metadata for filtering and display
    metadata: CaseMetadata = Field(..., description="Filterable metadata")
    
    # Display content
    display_title: str = Field(..., description="Human-readable title for display")
    display_snippet: str = Field(default="", description="Short snippet for search results")
    
    @property
    def vector_id(self) -> str:
        """
        Unique ID for the vector in FAISS.
        
        LEARNING POINT:
        FAISS uses integer IDs internally, but we map our string IDs
        to integers during indexing. This property gives us a consistent
        string identifier.
        """
        return self.chunk_id


class CaseSearchResult(BaseModel):
    """
    Search result returned from vector search.
    
    LEARNING POINT (RAG):
    Search results need:
    1. The matched content
    2. A relevance score (similarity)
    3. Enough metadata to display and cite
    """
    
    case_id: str
    chunk_id: str
    title: str
    snippet: str
    score: float = Field(..., description="Similarity score (0-1, higher is better)")
    metadata: CaseMetadata
    
    # For RAG context building
    full_text: Optional[str] = Field(None, description="Full chunk text for context")

