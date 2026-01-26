"""
Case Summarization for Legal Research (Gemini Version)
=======================================================

This module provides AI-assisted case summarization using Google's Gemini.

LEARNING POINT (RAG - Generation):
Summarization is a GENERATION task that uses case content as context.
This is the "G" in RAG, but with a twist:
- We're not generating new facts
- We're condensing existing case information
- The LLM must stay faithful to the source

Key principles for legal summarization:
1. NO HALLUCINATION: Only state what's in the case
2. CITE SOURCES: Reference specific parts of the judgment
3. STRUCTURE: Use consistent format (facts, issues, holding)
4. NEUTRAL TONE: Don't add interpretation
"""

import logging
from typing import Optional, List

try:
    from google import genai
    from google.genai import types
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False

from casemind.config import settings
from casemind.data.models import CourtCase, CaseSearchResult

logger = logging.getLogger(__name__)


# System prompt for summarization
SUMMARIZE_SYSTEM_PROMPT = """You are a legal research assistant specializing in Pakistani case law.
Your task is to summarize court cases accurately and concisely.

IMPORTANT RULES:
1. ONLY include information that appears in the provided case text
2. NEVER add facts, legal conclusions, or interpretations not in the source
3. Use neutral, professional legal language
4. If information is missing, say "Not specified in the provided text"
5. This is for research purposes, NOT legal advice

FORMAT YOUR SUMMARY AS:
## Case Overview
[Brief 1-2 sentence description]

## Key Facts
[Bullet points of relevant facts]

## Legal Issues
[The questions before the court]

## Holding/Decision
[What the court decided]

## Key Legal Principles
[Important precedents or principles established]

## Citations
[Cases and statutes referenced, if mentioned]
"""


class CaseSummarizer:
    """
    AI-assisted case summarization using Gemini.
    
    LEARNING POINT:
    Summarization uses LLM generation but:
    - Input is the FULL case text (not retrieved from search)
    - Output must be FAITHFUL to the source
    - Prompting is critical for quality
    
    USAGE:
        summarizer = CaseSummarizer()
        
        # Summarize from case object
        summary = summarizer.summarize(court_case)
        
        # Summarize from search result
        summary = summarizer.summarize_result(search_result)
    """
    
    def __init__(self, api_key: str = None, model: str = None):
        """
        Initialize the summarizer.
        
        Args:
            api_key: Gemini API key (default from settings)
            model: Model to use (default from settings)
        """
        self.api_key = api_key or settings.gemini_api_key
        self.model_name = model or settings.generation_model
        
        self.client = None
        if self.api_key and GENAI_AVAILABLE:
            try:
                self.client = genai.Client(api_key=self.api_key)
                logger.info(f"Gemini configured for summarization: {self.model_name}")
            except Exception as e:
                logger.warning(f"Failed to configure Gemini: {e}")
        else:
            logger.warning("No API key configured. Summarization will use placeholder.")
    
    def summarize(
        self,
        case: CourtCase,
        max_length: str = "medium"
    ) -> str:
        """
        Summarize a court case.
        
        LEARNING POINT:
        For summarization, we pass the case content as context.
        The LLM's job is to extract and organize, not create.
        
        Args:
            case: CourtCase object to summarize
            max_length: "short" (~200 words), "medium" (~400), "long" (~800)
            
        Returns:
            Formatted summary string
        """
        # Build the case content to summarize
        content = self._build_case_content(case)
        
        if not content or len(content.strip()) < 100:
            return "Insufficient case content available for summarization."
        
        # Determine length instruction
        length_instructions = {
            "short": "Provide a brief summary of about 200 words.",
            "medium": "Provide a detailed summary of about 400 words.",
            "long": "Provide a comprehensive summary of about 800 words.",
        }
        length_instruction = length_instructions.get(max_length, length_instructions["medium"])
        
        # Generate summary
        if not self.client:
            return self._placeholder_summary(case)
        
        try:
            prompt = f"""{SUMMARIZE_SYSTEM_PROMPT}

{length_instruction}

---

{content}"""
            
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.3,  # Low temperature for factual accuracy
                    max_output_tokens=1500,
                )
            )
            
            return response.text
            
        except Exception as e:
            logger.error(f"Summarization failed: {e}")
            return f"Error generating summary: {e}"
    
    def summarize_result(self, result: CaseSearchResult) -> str:
        """
        Summarize a case from a search result.
        
        Args:
            result: CaseSearchResult from search
            
        Returns:
            Summary of the case chunk
        """
        if not result.full_text:
            return "No case content available for summarization."
        
        if not self.client:
            return f"**{result.title}**\n\n{result.snippet}"
        
        try:
            prompt = f"""{SUMMARIZE_SYSTEM_PROMPT}

Provide a brief summary (about 150 words) of this case content:

---

{result.full_text}"""
            
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.3,
                    max_output_tokens=500,
                )
            )
            
            return f"**{result.title}**\n\n{response.text}"
            
        except Exception as e:
            logger.error(f"Summarization failed: {e}")
            return f"**{result.title}**\n\n{result.snippet}"
    
    def _build_case_content(self, case: CourtCase) -> str:
        """Build the content string for summarization."""
        parts = []
        
        if case.title:
            parts.append(f"**Case:** {case.title}")
        
        if case.citation:
            parts.append(f"**Citation:** {case.citation}")
        
        if case.court:
            parts.append(f"**Court:** {case.court}")
        
        if case.bench:
            parts.append(f"**Bench:** {case.bench}")
        
        if case.year:
            parts.append(f"**Year:** {case.year}")
        
        if case.headnotes:
            parts.append(f"\n**Headnotes:**\n{case.headnotes}")
        
        if case.judgment_text:
            parts.append(f"\n**Judgment:**\n{case.judgment_text}")
        
        return "\n".join(parts)
    
    def _placeholder_summary(self, case: CourtCase) -> str:
        """Generate placeholder when no API key is available."""
        return f"""## Case Overview
{case.title or 'Title not available'}

## Key Facts
Information extracted from case metadata:
- Court: {case.court or 'Not specified'}
- Year: {case.year or 'Not specified'}
- Matter: {case.matter or 'Not specified'}

## Note
Full AI summarization requires Gemini API key configuration.
The case text is available for manual review.
"""
    
    def batch_summarize(
        self,
        cases: List[CourtCase],
        max_length: str = "short"
    ) -> List[str]:
        """
        Summarize multiple cases.
        
        Args:
            cases: List of CourtCase objects
            max_length: Summary length
            
        Returns:
            List of summaries
        """
        return [self.summarize(case, max_length) for case in cases]


# Convenience function
def summarize_case(case: CourtCase) -> str:
    """
    Quick summarization function.
    
    USAGE:
        from casemind.research.summarizer import summarize_case
        
        summary = summarize_case(court_case)
        print(summary)
    """
    summarizer = CaseSummarizer()
    return summarizer.summarize(case)
