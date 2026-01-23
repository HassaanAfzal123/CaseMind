"""
Text Processing for RAG Embeddings
====================================

This module converts court cases into text suitable for embedding.

LEARNING POINT (RAG - Text Preparation):
The quality of your RAG system depends heavily on HOW you prepare text for embedding.

Key concepts:
1. SEARCHABLE TEXT: What gets embedded (vector representation)
2. CHUNKING: Breaking large documents into smaller pieces
3. CONTEXT PRESERVATION: Ensuring chunks maintain meaning

WHY CHUNKING MATTERS:
- Embedding models have token limits (8191 for text-embedding-3-small)
- Smaller chunks = more precise matching but less context
- Larger chunks = more context but may dilute relevance
- Overlapping chunks help maintain continuity

CHUNK SIZE GUIDELINES:
- 200-500 tokens: Good for Q&A and precise matching
- 500-1000 tokens: Good for summarization and broader context
- We use ~500 tokens as a balanced default for legal text
"""

import re
import logging
from typing import List, Optional, Generator
from dataclasses import dataclass

try:
    import tiktoken
    TIKTOKEN_AVAILABLE = True
except ImportError:
    TIKTOKEN_AVAILABLE = False
    
from casemind.data.models import CourtCase, ProcessedCase, CaseMetadata
from casemind.config import settings

logger = logging.getLogger(__name__)


@dataclass
class TextChunk:
    """
    A chunk of text ready for embedding.
    
    LEARNING POINT:
    We keep track of character offsets so we can:
    1. Highlight matched sections in the original document
    2. Extract surrounding context if needed
    """
    text: str
    start_char: int
    end_char: int
    token_count: int


class TextProcessor:
    """
    Processes court cases into text suitable for vector embedding.
    
    LEARNING POINT (RAG Pipeline):
    This class handles the "Document Processing" stage of RAG:
    
    Raw Data → [Parse] → CourtCase → [Process] → ProcessedCase → [Embed] → Vector
                          ↑                        ↑
                      parser.py              THIS MODULE
    
    USAGE:
        processor = TextProcessor()
        
        # Process a single case
        processed_cases = processor.process_case(court_case)
        
        # Process in batches
        for batch in processor.process_batch(cases, batch_size=100):
            embed_and_index(batch)
    """
    
    def __init__(
        self,
        max_tokens: int = None,
        overlap_tokens: int = None,
        embedding_model: str = None
    ):
        """
        Initialize the text processor.
        
        Args:
            max_tokens: Maximum tokens per chunk (default from settings)
            overlap_tokens: Token overlap between chunks (default from settings)
            embedding_model: Model name for tokenizer (default from settings)
        """
        self.max_tokens = max_tokens or settings.max_tokens_per_chunk
        self.overlap_tokens = overlap_tokens or settings.chunk_overlap_tokens
        self.embedding_model = embedding_model or settings.embedding_model
        
        # Initialize tokenizer
        # LEARNING POINT: We use the same tokenizer as the embedding model
        # to get accurate token counts
        self._tokenizer = None
        if TIKTOKEN_AVAILABLE:
            try:
                # text-embedding-3-small uses cl100k_base encoding
                self._tokenizer = tiktoken.get_encoding("cl100k_base")
            except Exception as e:
                logger.warning(f"Could not load tiktoken: {e}")
    
    def count_tokens(self, text: str) -> int:
        """
        Count tokens in text.
        
        LEARNING POINT:
        Accurate token counting is important because:
        1. Embedding models have hard token limits
        2. Token count affects chunking decisions
        3. Approximation (chars/4) is often wrong for legal text
        """
        if self._tokenizer:
            return len(self._tokenizer.encode(text))
        else:
            # Rough approximation: ~4 chars per token for English
            # Legal text often has longer words, so use 3.5
            return len(text) // 4
    
    def process_case(self, case: CourtCase) -> List[ProcessedCase]:
        """
        Convert a CourtCase into ProcessedCase objects.
        
        LEARNING POINT:
        A single case may become MULTIPLE ProcessedCase objects because:
        1. Long judgments need to be chunked
        2. Each chunk gets its own embedding
        3. During search, individual chunks are matched
        
        Args:
            case: The court case to process
            
        Returns:
            List of ProcessedCase objects (one per chunk)
        """
        # Step 1: Build searchable text from case data
        searchable_text = self._build_searchable_text(case)
        
        # Step 2: Chunk the text if it's too long
        chunks = self._chunk_text(searchable_text)
        
        # Step 3: Create ProcessedCase for each chunk
        metadata = case.to_metadata()
        display_title = self._build_display_title(case)
        
        processed_cases = []
        total_chunks = len(chunks)
        
        for idx, chunk in enumerate(chunks):
            chunk_id = f"{case.case_id}_chunk_{idx}"
            
            processed = ProcessedCase(
                case_id=case.case_id,
                chunk_id=chunk_id,
                chunk_index=idx,
                total_chunks=total_chunks,
                searchable_text=chunk.text,
                metadata=metadata,
                display_title=display_title,
                display_snippet=self._build_snippet(chunk.text),
            )
            processed_cases.append(processed)
        
        return processed_cases
    
    def _build_searchable_text(self, case: CourtCase) -> str:
        """
        Build the text that will be embedded for search.
        
        LEARNING POINT (RAG - Text Construction):
        What you include in searchable text affects what queries will match.
        
        Strategy:
        1. Include title and key metadata (helps match case citations)
        2. Include headnotes if available (usually most relevant)
        3. Include judgment text (full content)
        4. DON'T include noise (page numbers, formatting artifacts)
        
        The order matters for chunking - we want important info at the start.
        """
        parts = []
        
        # Part 1: Case identification (always searchable)
        if case.title:
            parts.append(f"Case: {case.title}")
        
        if case.case_number:
            parts.append(f"Case Number: {case.case_number}")
        
        if case.citation:
            parts.append(f"Citation: {case.citation}")
        
        # Part 2: Court and bench (helps filter by authority)
        if case.court:
            parts.append(f"Court: {case.court}")
        
        if case.bench:
            parts.append(f"Bench: {case.bench}")
        
        # Part 3: Classification (helps match by matter type)
        if case.matter:
            parts.append(f"Matter: {case.matter}")
        
        if case.year:
            parts.append(f"Year: {case.year}")
        
        # Part 4: Parties (often searched by party names)
        if case.petitioner:
            parts.append(f"Petitioner: {case.petitioner}")
        
        if case.respondent:
            parts.append(f"Respondent: {case.respondent}")
        
        # Part 5: Headnotes (usually the most search-relevant content)
        # LEARNING POINT: Headnotes are often better for matching than full text
        # because they summarize the key legal points
        if case.headnotes:
            parts.append(f"\nHeadnotes:\n{self._clean_text(case.headnotes)}")
        
        # Part 6: Judgment text (full content)
        if case.judgment_text:
            cleaned_judgment = self._clean_text(case.judgment_text)
            parts.append(f"\nJudgment:\n{cleaned_judgment}")
        
        return "\n".join(parts)
    
    def _clean_text(self, text: str) -> str:
        """
        Clean text for embedding.
        
        LEARNING POINT:
        Cleaning improves embedding quality by:
        1. Removing noise that doesn't add semantic meaning
        2. Normalizing whitespace for consistent tokenization
        3. Removing artifacts from PDF extraction
        """
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove common PDF artifacts
        text = re.sub(r'Page \d+ of \d+', '', text)
        text = re.sub(r'-{3,}', '', text)  # Horizontal rules
        text = re.sub(r'_{3,}', '', text)  # Underscores
        
        # Remove URLs (usually not semantically meaningful)
        text = re.sub(r'https?://\S+', '', text)
        
        # Normalize quotes
        text = text.replace('"', '"').replace('"', '"')
        text = text.replace(''', "'").replace(''', "'")
        
        # Remove leading/trailing whitespace
        text = text.strip()
        
        return text
    
    def _chunk_text(self, text: str) -> List[TextChunk]:
        """
        Split text into chunks for embedding.
        
        LEARNING POINT (RAG - Chunking Strategies):
        There are several chunking strategies:
        
        1. Fixed-size chunks: Simple but may break mid-sentence
        2. Sentence-based: Better boundaries but variable size
        3. Paragraph-based: Natural breaks but may be too large
        4. Semantic: Use LLM to find topic boundaries (expensive)
        
        We use PARAGRAPH-AWARE chunking:
        - Try to break at paragraph boundaries
        - Fall back to sentence boundaries
        - Overlap helps maintain context across chunks
        """
        token_count = self.count_tokens(text)
        
        # If text fits in one chunk, return it directly
        if token_count <= self.max_tokens:
            return [TextChunk(
                text=text,
                start_char=0,
                end_char=len(text),
                token_count=token_count
            )]
        
        chunks = []
        
        # Split into paragraphs first
        paragraphs = self._split_into_paragraphs(text)
        
        current_chunk_text = ""
        current_chunk_start = 0
        current_tokens = 0
        char_position = 0
        
        for para in paragraphs:
            para_tokens = self.count_tokens(para)
            
            # If single paragraph is too large, split it further
            if para_tokens > self.max_tokens:
                # Save current chunk if it has content
                if current_chunk_text.strip():
                    chunks.append(TextChunk(
                        text=current_chunk_text.strip(),
                        start_char=current_chunk_start,
                        end_char=char_position,
                        token_count=current_tokens
                    ))
                
                # Split the large paragraph into sentences
                sentence_chunks = self._chunk_large_paragraph(para, char_position)
                chunks.extend(sentence_chunks)
                
                char_position += len(para) + 1
                current_chunk_text = ""
                current_chunk_start = char_position
                current_tokens = 0
                continue
            
            # Check if adding this paragraph exceeds limit
            if current_tokens + para_tokens > self.max_tokens:
                # Save current chunk
                if current_chunk_text.strip():
                    chunks.append(TextChunk(
                        text=current_chunk_text.strip(),
                        start_char=current_chunk_start,
                        end_char=char_position,
                        token_count=current_tokens
                    ))
                
                # Start new chunk with overlap
                overlap_text = self._get_overlap_text(current_chunk_text)
                current_chunk_text = overlap_text + para + "\n"
                current_chunk_start = char_position - len(overlap_text)
                current_tokens = self.count_tokens(current_chunk_text)
            else:
                current_chunk_text += para + "\n"
                current_tokens += para_tokens
            
            char_position += len(para) + 1
        
        # Don't forget the last chunk
        if current_chunk_text.strip():
            chunks.append(TextChunk(
                text=current_chunk_text.strip(),
                start_char=current_chunk_start,
                end_char=char_position,
                token_count=self.count_tokens(current_chunk_text)
            ))
        
        return chunks
    
    def _split_into_paragraphs(self, text: str) -> List[str]:
        """Split text into paragraphs."""
        # Split on double newlines or indented lines
        paragraphs = re.split(r'\n\s*\n|\n(?=\s{4,})', text)
        return [p.strip() for p in paragraphs if p.strip()]
    
    def _chunk_large_paragraph(self, paragraph: str, start_offset: int) -> List[TextChunk]:
        """
        Chunk a paragraph that's too large by splitting on sentences.
        
        LEARNING POINT:
        Sentence boundary detection in legal text is tricky because:
        - Many abbreviations (e.g., "v." for versus)
        - Section references (e.g., "S. 302")
        - Citations with periods
        """
        # Simple sentence splitting (can be improved with NLP)
        sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z])', paragraph)
        
        chunks = []
        current_text = ""
        current_start = start_offset
        current_tokens = 0
        char_pos = start_offset
        
        for sentence in sentences:
            sentence_tokens = self.count_tokens(sentence)
            
            if current_tokens + sentence_tokens > self.max_tokens:
                if current_text.strip():
                    chunks.append(TextChunk(
                        text=current_text.strip(),
                        start_char=current_start,
                        end_char=char_pos,
                        token_count=current_tokens
                    ))
                current_text = sentence + " "
                current_start = char_pos
                current_tokens = sentence_tokens
            else:
                current_text += sentence + " "
                current_tokens += sentence_tokens
            
            char_pos += len(sentence) + 1
        
        if current_text.strip():
            chunks.append(TextChunk(
                text=current_text.strip(),
                start_char=current_start,
                end_char=char_pos,
                token_count=current_tokens
            ))
        
        return chunks
    
    def _get_overlap_text(self, text: str) -> str:
        """
        Get the end portion of text for overlap with next chunk.
        
        LEARNING POINT:
        Overlap ensures that:
        1. Context isn't lost at chunk boundaries
        2. Queries spanning two chunks can still match
        3. The overlap should be meaningful (sentence boundary)
        """
        if not text or self.overlap_tokens <= 0:
            return ""
        
        # Get last few sentences that fit in overlap
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        overlap = ""
        tokens = 0
        
        for sentence in reversed(sentences):
            sentence_tokens = self.count_tokens(sentence)
            if tokens + sentence_tokens > self.overlap_tokens:
                break
            overlap = sentence + " " + overlap
            tokens += sentence_tokens
        
        return overlap.strip() + "\n\n" if overlap else ""
    
    def _build_display_title(self, case: CourtCase) -> str:
        """Build a human-readable title for display."""
        parts = []
        
        if case.title:
            parts.append(case.title)
        elif case.petitioner and case.respondent:
            parts.append(f"{case.petitioner} vs. {case.respondent}")
        elif case.case_number:
            parts.append(case.case_number)
        else:
            parts.append(f"Case {case.case_id[:8]}")
        
        if case.year:
            parts.append(f"({case.year})")
        
        if case.court:
            parts.append(f"- {case.court}")
        
        return " ".join(parts)
    
    def _build_snippet(self, text: str, max_length: int = 200) -> str:
        """Build a short snippet for search results display."""
        # Take first paragraph or first N characters
        first_para = text.split('\n\n')[0] if '\n\n' in text else text
        
        if len(first_para) <= max_length:
            return first_para
        
        # Truncate at word boundary
        truncated = first_para[:max_length].rsplit(' ', 1)[0]
        return truncated + "..."
    
    def process_batch(
        self,
        cases: List[CourtCase],
        batch_size: int = None
    ) -> Generator[List[ProcessedCase], None, None]:
        """
        Process cases in batches.
        
        LEARNING POINT:
        Batch processing is important for:
        1. Memory management with large datasets
        2. Progress tracking
        3. Checkpoint/resume capability
        
        Yields batches of ProcessedCase objects.
        """
        batch_size = batch_size or settings.batch_size
        current_batch = []
        
        for case in cases:
            processed = self.process_case(case)
            current_batch.extend(processed)
            
            if len(current_batch) >= batch_size:
                yield current_batch
                current_batch = []
        
        # Yield remaining items
        if current_batch:
            yield current_batch


# Convenience function
def process_case(case: CourtCase) -> List[ProcessedCase]:
    """
    Process a single case using default settings.
    
    USAGE:
        from casemind.data.text_processor import process_case
        
        processed = process_case(court_case)
        for chunk in processed:
            print(f"Chunk {chunk.chunk_index}: {len(chunk.searchable_text)} chars")
    """
    processor = TextProcessor()
    return processor.process_case(case)

