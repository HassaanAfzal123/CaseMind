"""
Legal Document Templates
=========================

This module defines templates for legal document generation.

LEARNING POINT (RAG - Structured Generation):
Templates help ensure:
1. Generated documents follow proper legal format
2. Required sections are included
3. Appropriate disclaimers are added
4. Output is consistent and professional

These are STRUCTURAL templates, not content generators.
The LLM fills in the sections based on user-provided facts.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from enum import Enum


class DocumentType(str, Enum):
    """Types of legal documents supported."""
    WRIT_PETITION = "writ_petition"
    CIVIL_SUIT = "civil_suit"
    CRIMINAL_COMPLAINT = "criminal_complaint"
    APPEAL = "appeal"
    APPLICATION = "application"
    AFFIDAVIT = "affidavit"
    LEGAL_NOTICE = "legal_notice"


@dataclass
class DocumentSection:
    """
    A section of a legal document.
    
    LEARNING POINT:
    Breaking documents into sections allows:
    - Targeted prompting for each section
    - Validation of required content
    - Incremental generation
    """
    name: str
    description: str
    required: bool = True
    prompt_hint: str = ""
    example: str = ""


@dataclass
class DocumentTemplate:
    """
    Template for a legal document type.
    
    USAGE:
        template = get_template(DocumentType.WRIT_PETITION)
        
        # Get sections
        for section in template.sections:
            print(f"{section.name}: {section.description}")
    """
    document_type: DocumentType
    title: str
    description: str
    jurisdiction: str = "Pakistan"
    sections: List[DocumentSection] = field(default_factory=list)
    header_format: str = ""
    footer_format: str = ""
    
    # Disclaimer is ALWAYS included
    disclaimer: str = """
---
IMPORTANT DISCLAIMER:
This is a FIRST DRAFT generated for educational/preliminary purposes only.
This document does NOT constitute legal advice.
Before filing, this document MUST be reviewed by a qualified legal professional.
The system and its creators bear no responsibility for the use of this draft.
---
"""


# Pre-defined templates for Pakistani legal documents
TEMPLATES: Dict[DocumentType, DocumentTemplate] = {
    DocumentType.WRIT_PETITION: DocumentTemplate(
        document_type=DocumentType.WRIT_PETITION,
        title="Constitutional Petition under Article 199",
        description="Petition to High Court for enforcement of fundamental rights",
        sections=[
            DocumentSection(
                name="heading",
                description="Court name, case type, and parties",
                prompt_hint="Include the High Court name (e.g., Lahore High Court), the nature of the petition (Writ Petition), and full names of petitioner and respondent.",
                example="IN THE LAHORE HIGH COURT, LAHORE\nJUDICIAL SIDE\n\nWRIT PETITION No. _____ of 2024"
            ),
            DocumentSection(
                name="parties",
                description="Details of petitioner(s) and respondent(s)",
                prompt_hint="List each party with their full name, parentage, CNIC, address, and role (Petitioner/Respondent).",
            ),
            DocumentSection(
                name="preliminary_objection",
                description="Statement on jurisdiction and maintainability",
                prompt_hint="Explain why this court has jurisdiction under Article 199 of the Constitution.",
            ),
            DocumentSection(
                name="facts",
                description="Concise statement of material facts",
                prompt_hint="Present facts chronologically. Number each paragraph. Be factual, not argumentative.",
            ),
            DocumentSection(
                name="grounds",
                description="Legal grounds for the petition",
                prompt_hint="List each ground as a separate numbered point. Cite relevant constitutional provisions.",
            ),
            DocumentSection(
                name="prayer",
                description="Relief sought from the court",
                prompt_hint="Specify exactly what orders are sought. Be precise and reasonable.",
            ),
            DocumentSection(
                name="verification",
                description="Verification by the petitioner",
                prompt_hint="Standard verification affirming facts are true to the best of knowledge.",
            ),
        ],
        header_format="""IN THE {court_name}
{court_location}
JUDICIAL SIDE

WRIT PETITION No. _____ of {year}

{petitioner_name}
    Petitioner
VERSUS

{respondent_name}
    Respondent(s)
""",
    ),
    
    DocumentType.LEGAL_NOTICE: DocumentTemplate(
        document_type=DocumentType.LEGAL_NOTICE,
        title="Legal Notice",
        description="Formal notice before initiating legal proceedings",
        sections=[
            DocumentSection(
                name="sender_details",
                description="Details of the sender/client",
                prompt_hint="Include full name, address, and contact of the person sending the notice.",
            ),
            DocumentSection(
                name="recipient_details",
                description="Details of the recipient",
                prompt_hint="Include full name, designation (if applicable), and address of recipient.",
            ),
            DocumentSection(
                name="subject",
                description="Subject line of the notice",
                prompt_hint="Brief description of the matter (e.g., 'Re: Demand for Payment of Outstanding Dues').",
            ),
            DocumentSection(
                name="facts",
                description="Statement of facts and grievance",
                prompt_hint="Present facts clearly and chronologically. Be specific about dates and amounts.",
            ),
            DocumentSection(
                name="demand",
                description="Specific demand or action required",
                prompt_hint="Clearly state what action is required and the timeframe (usually 15-30 days).",
            ),
            DocumentSection(
                name="consequence",
                description="Consequence of non-compliance",
                prompt_hint="State that legal proceedings will be initiated if demand is not met.",
            ),
        ],
    ),
    
    DocumentType.AFFIDAVIT: DocumentTemplate(
        document_type=DocumentType.AFFIDAVIT,
        title="Affidavit",
        description="Sworn statement of facts",
        sections=[
            DocumentSection(
                name="deponent_details",
                description="Details of the person making the affidavit",
                prompt_hint="Full name, parentage, CNIC, age, occupation, and address.",
            ),
            DocumentSection(
                name="statements",
                description="Numbered statements of fact",
                prompt_hint="Each statement should be factual and verifiable. Number each statement.",
            ),
            DocumentSection(
                name="verification",
                description="Verification and oath",
                prompt_hint="Standard verification that statements are true to the deponent's knowledge.",
            ),
        ],
    ),
}


def get_template(doc_type: DocumentType) -> DocumentTemplate:
    """
    Get the template for a document type.
    
    Args:
        doc_type: Type of document
        
    Returns:
        DocumentTemplate for the specified type
    """
    if doc_type not in TEMPLATES:
        raise ValueError(f"No template for document type: {doc_type}")
    return TEMPLATES[doc_type]


def list_templates() -> List[Dict[str, str]]:
    """
    List all available document templates.
    
    Returns:
        List of dicts with document type info
    """
    return [
        {
            "type": doc_type.value,
            "title": template.title,
            "description": template.description,
        }
        for doc_type, template in TEMPLATES.items()
    ]

