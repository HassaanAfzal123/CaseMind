"""
RAG Pipeline for Document Drafting (Gemini Version)
=====================================================

This module implements RAG for generating legal document drafts using Gemini.

LEARNING POINT (RAG - The Complete Pipeline):
This is a full RAG implementation:

1. USER CONTENT INGESTION
   - User provides facts/documents
   - We process and embed them (temporarily)
   
2. RETRIEVAL (on user content)
   - For each section to generate
   - Find relevant parts of user content
   
3. AUGMENTED GENERATION
   - Combine template + retrieved content + prompt
   - LLM generates the section
   
4. ASSEMBLY
   - Combine all sections into final document
   - Add disclaimers

CRITICAL: This RAG only searches USER content, not the case database!
"""

import logging
from typing import List, Dict, Any, Optional
import numpy as np

try:
    from google import genai
    from google.genai import types
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False

from casemind.config import settings
from casemind.vectorstore.embeddings import EmbeddingGenerator
from casemind.drafting.templates import (
    DocumentTemplate, 
    DocumentType, 
    get_template,
    DocumentSection
)

logger = logging.getLogger(__name__)


# System prompt for drafting
DRAFTING_SYSTEM_PROMPT = """You are a legal drafting assistant for Pakistani law.
Your task is to help draft legal documents based on facts provided by the user.

CRITICAL RULES:
1. ONLY use facts explicitly provided by the user
2. NEVER invent or assume facts not provided
3. Use formal legal language appropriate for Pakistani courts
4. Follow the specific format requested
5. If essential information is missing, indicate it with [TO BE FILLED]
6. This is a FIRST DRAFT - always include appropriate caveats

You are helping create a draft, not providing legal advice.
"""


class DraftingPipeline:
    """
    RAG pipeline for legal document drafting using Gemini.
    
    LEARNING POINT (RAG Architecture):
    
    This pipeline shows the complete RAG pattern:
    
    [User Facts] → [Embed] → [User Content Index]
                                    ↓
    [Template Section] → [Query] → [Retrieve Relevant Facts]
                                    ↓
                         [Prompt = Template + Facts]
                                    ↓
                            [LLM Generation]
                                    ↓
                          [Section Content]
    
    Repeat for each section, then assemble.
    
    USAGE:
        pipeline = DraftingPipeline()
        
        # Provide user facts
        facts = '''
        My client purchased property on 15 March 2020.
        The seller has not transferred the title despite full payment.
        Multiple notices were sent but ignored.
        '''
        
        # Generate draft
        draft = pipeline.generate(
            document_type=DocumentType.WRIT_PETITION,
            user_content=facts,
            additional_context={
                "petitioner_name": "Muhammad Ahmad",
                "respondent_name": "Land Registration Authority"
            }
        )
    """
    
    def __init__(
        self,
        api_key: str = None,
        model: str = None,
    ):
        """
        Initialize the drafting pipeline.
        
        Args:
            api_key: Gemini API key
            model: Generation model to use
        """
        self.api_key = api_key or settings.gemini_api_key
        self.model_name = model or settings.generation_model
        self.embedder = EmbeddingGenerator(api_key=self.api_key)
        
        self.client = None
        if self.api_key and GENAI_AVAILABLE:
            try:
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                logger.warning(f"Failed to configure Gemini: {e}")
    
    def generate(
        self,
        document_type: DocumentType,
        user_content: str,
        additional_context: Dict[str, str] = None,
    ) -> str:
        """
        Generate a legal document draft.
        
        LEARNING POINT:
        The generation process:
        1. Get template for document type
        2. Index user content for retrieval
        3. For each section, retrieve relevant facts and generate
        4. Assemble sections into complete document
        
        Args:
            document_type: Type of document to generate
            user_content: User-provided facts and information
            additional_context: Additional details (names, dates, etc.)
            
        Returns:
            Complete document draft as string
        """
        template = get_template(document_type)
        additional_context = additional_context or {}
        
        logger.info(f"Generating {template.title}")
        
        # Step 1: Index user content for retrieval
        # LEARNING POINT: We create a temporary mini-index for user content
        content_chunks = self._chunk_user_content(user_content)
        chunk_embeddings = self.embedder.embed_batch(content_chunks)
        
        # Step 2: Generate each section
        sections_content = {}
        
        for section in template.sections:
            section_content = self._generate_section(
                section=section,
                template=template,
                content_chunks=content_chunks,
                chunk_embeddings=chunk_embeddings,
                additional_context=additional_context,
            )
            sections_content[section.name] = section_content
        
        # Step 3: Assemble document
        document = self._assemble_document(
            template=template,
            sections=sections_content,
            additional_context=additional_context,
        )
        
        return document
    
    def _chunk_user_content(self, content: str) -> List[str]:
        """
        Split user content into chunks for retrieval.
        
        LEARNING POINT:
        User content is typically smaller than case law,
        so we can use simpler chunking (paragraph-based).
        """
        # Split by paragraphs
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        
        # If very few paragraphs, split by sentences
        if len(paragraphs) < 3:
            import re
            sentences = re.split(r'(?<=[.!?])\s+', content)
            return [s.strip() for s in sentences if s.strip()]
        
        return paragraphs
    
    def _generate_section(
        self,
        section: DocumentSection,
        template: DocumentTemplate,
        content_chunks: List[str],
        chunk_embeddings: np.ndarray,
        additional_context: Dict[str, str],
    ) -> str:
        """
        Generate content for a single section.
        
        LEARNING POINT (RAG - Section Generation):
        For each section:
        1. Create a query based on section description
        2. Retrieve most relevant user content
        3. Generate section with LLM
        """
        if not self.client:
            return f"[{section.name.upper()}: Requires API key for generation]"
        
        # Step 1: Create query for this section
        query = f"Information relevant for {section.name}: {section.description}"
        query_embedding = self.embedder.embed_query(query)
        
        # Step 2: Find relevant chunks (simple cosine similarity)
        if len(chunk_embeddings) > 0:
            similarities = np.dot(chunk_embeddings, query_embedding)
            top_indices = np.argsort(similarities)[-3:][::-1]  # Top 3
            relevant_content = "\n".join([content_chunks[i] for i in top_indices])
        else:
            relevant_content = "No content provided"
        
        # Step 3: Build prompt
        prompt = f"""{DRAFTING_SYSTEM_PROMPT}

Generate the {section.name} section for a {template.title}.

SECTION DESCRIPTION: {section.description}
{f'HINT: {section.prompt_hint}' if section.prompt_hint else ''}
{f'EXAMPLE FORMAT: {section.example}' if section.example else ''}

USER-PROVIDED INFORMATION:
{relevant_content}

ADDITIONAL DETAILS:
{chr(10).join(f'- {k}: {v}' for k, v in additional_context.items()) if additional_context else 'None provided'}

Generate ONLY the {section.name} section. Use formal legal language.
If essential information is missing, use [TO BE FILLED].
"""
        
        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.4,  # Slightly creative but factual
                    max_output_tokens=1000,
                )
            )
            
            return response.text.strip()
            
        except Exception as e:
            logger.error(f"Section generation failed: {e}")
            return f"[Error generating {section.name}: {e}]"
    
    def _assemble_document(
        self,
        template: DocumentTemplate,
        sections: Dict[str, str],
        additional_context: Dict[str, str],
    ) -> str:
        """
        Assemble sections into a complete document.
        
        LEARNING POINT:
        Assembly ensures consistent formatting and required elements.
        """
        parts = []
        
        # Title
        parts.append(f"# {template.title}")
        parts.append(f"*Jurisdiction: {template.jurisdiction}*\n")
        
        # Disclaimer at top
        parts.append(template.disclaimer)
        
        # Each section
        for section in template.sections:
            section_content = sections.get(section.name, "[SECTION MISSING]")
            parts.append(f"## {section.name.replace('_', ' ').title()}")
            parts.append(section_content)
            parts.append("")  # Blank line
        
        # Disclaimer at bottom
        parts.append(template.disclaimer)
        
        return "\n".join(parts)
    
    def generate_from_template_only(
        self,
        document_type: DocumentType,
        context: Dict[str, str],
    ) -> str:
        """
        Generate a document skeleton without user content.
        
        Useful for understanding what information is needed.
        """
        template = get_template(document_type)
        
        parts = [f"# {template.title}\n"]
        parts.append(template.disclaimer)
        
        for section in template.sections:
            parts.append(f"## {section.name.replace('_', ' ').title()}")
            parts.append(f"*{section.description}*")
            if section.prompt_hint:
                parts.append(f"\n**Guidelines:** {section.prompt_hint}")
            if section.example:
                parts.append(f"\n**Example:**\n```\n{section.example}\n```")
            parts.append(f"\n[Enter {section.name} content here]\n")
        
        return "\n".join(parts)


# Convenience function
def generate_draft(
    document_type: DocumentType,
    facts: str,
    details: Dict[str, str] = None
) -> str:
    """
    Quick draft generation.
    
    USAGE:
        from casemind.drafting import generate_draft, DocumentType
        
        draft = generate_draft(
            DocumentType.LEGAL_NOTICE,
            facts="Client sold goods worth Rs. 500,000 to XYZ Company...",
            details={"client_name": "ABC Trading", "recipient": "XYZ Company"}
        )
    """
    pipeline = DraftingPipeline()
    return pipeline.generate(document_type, facts, details)
