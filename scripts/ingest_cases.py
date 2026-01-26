"""
Case Ingestion Script
======================

This script demonstrates the complete pipeline for ingesting cases into CaseMind.

LEARNING POINT (RAG - Data Pipeline):
Ingestion is a CRITICAL step that happens ONCE (or periodically):

Raw JSON Files
    ↓
[1] PARSE: Load and validate JSON → CourtCase objects
    ↓
[2] PROCESS: Clean text and chunk → ProcessedCase objects
    ↓
[3] EMBED: Generate vectors → numpy arrays
    ↓
[4] INDEX: Add to FAISS → Searchable index

This script handles all four steps with:
- Progress tracking
- Error recovery
- Batch processing
- Memory management

USAGE:
    # From project root, with venv activated:
    python scripts/ingest_cases.py --input data/raw/cases.json --index cases_index
    
    # For a directory of JSON files:
    python scripts/ingest_cases.py --input data/raw/ --index cases_index
    
    # With custom batch size:
    python scripts/ingest_cases.py --input data/raw/ --index cases_index --batch-size 50
"""

import argparse
import logging
import sys
from pathlib import Path
from typing import List, Iterator
from datetime import datetime

# Add project root to path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from tqdm import tqdm

from casemind.config import settings
from casemind.data.parser import CaseParser
from casemind.data.text_processor import TextProcessor
from casemind.data.models import CourtCase, ProcessedCase
from casemind.vectorstore.embeddings import EmbeddingGenerator
from casemind.vectorstore.faiss_store import FAISSStore

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Ingest Pakistani court cases into CaseMind",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    # Ingest from a single JSON file
    python scripts/ingest_cases.py --input data/raw/cases.json --index my_index
    
    # Ingest from a directory of JSON files
    python scripts/ingest_cases.py --input data/raw/ --index my_index
    
    # Resume a previous ingestion
    python scripts/ingest_cases.py --input data/raw/ --index my_index --resume
        """
    )
    
    parser.add_argument(
        '--input', '-i',
        type=str,
        required=True,
        help='Path to JSON file or directory containing case files'
    )
    
    parser.add_argument(
        '--index', '-n',
        type=str,
        default='cases_index',
        help='Name for the FAISS index (default: cases_index)'
    )
    
    parser.add_argument(
        '--batch-size', '-b',
        type=int,
        default=100,
        help='Number of cases to process in each batch (default: 100)'
    )
    
    parser.add_argument(
        '--max-cases', '-m',
        type=int,
        default=None,
        help='Maximum number of cases to ingest (for testing)'
    )
    
    parser.add_argument(
        '--resume', '-r',
        action='store_true',
        help='Resume from existing index (add new cases)'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Parse and process but do not embed or index (for testing)'
    )
    
    return parser.parse_args()


def ingest_cases(
    input_path: Path,
    index_name: str,
    batch_size: int = 100,
    max_cases: int = None,
    resume: bool = False,
    dry_run: bool = False,
) -> dict:
    """
    Main ingestion function.
    
    LEARNING POINT (RAG - Batch Processing):
    For large datasets (500k cases), we must:
    1. Process in batches (memory management)
    2. Track progress (resumability)
    3. Handle failures gracefully
    
    Returns:
        Statistics dictionary
    """
    stats = {
        'start_time': datetime.now().isoformat(),
        'cases_parsed': 0,
        'chunks_created': 0,
        'vectors_indexed': 0,
        'errors': 0,
    }
    
    # Ensure directories exist
    settings.ensure_directories()
    
    # Initialize components
    parser = CaseParser()
    processor = TextProcessor()
    embedder = EmbeddingGenerator()
    
    # Initialize or load FAISS store
    if resume:
        try:
            store = FAISSStore.load(index_name)
            logger.info(f"Resumed index with {store.size} existing vectors")
        except FileNotFoundError:
            logger.info("No existing index found, creating new one")
            store = FAISSStore()
    else:
        store = FAISSStore()
    
    # Parse cases from input
    input_path = Path(input_path)
    if input_path.is_file():
        cases_iter = parser.parse_file(input_path)
    else:
        cases_iter = parser.parse_directory(input_path)
    
    # Process in batches
    current_batch_cases: List[ProcessedCase] = []
    current_batch_texts: List[str] = []
    
    # Use tqdm for progress (estimate if we don't know total)
    cases_iter = tqdm(cases_iter, desc="Processing cases", unit="case")
    
    try:
        for case_num, case in enumerate(cases_iter):
            # Check max_cases limit
            if max_cases and case_num >= max_cases:
                logger.info(f"Reached max_cases limit ({max_cases})")
                break
            
            stats['cases_parsed'] += 1
            
            try:
                # Step 2: Process case into chunks
                processed_chunks = processor.process_case(case)
                
                for chunk in processed_chunks:
                    # Skip if already in index (for resume)
                    if resume and chunk.chunk_id in store.chunk_to_id:
                        continue
                    
                    current_batch_cases.append(chunk)
                    current_batch_texts.append(chunk.searchable_text)
                    stats['chunks_created'] += 1
                
                # Process batch when full
                if len(current_batch_cases) >= batch_size:
                    if not dry_run:
                        _index_batch(
                            store, embedder,
                            current_batch_cases, current_batch_texts
                        )
                        stats['vectors_indexed'] += len(current_batch_cases)
                    
                    current_batch_cases = []
                    current_batch_texts = []
                    
                    # Update progress bar description
                    cases_iter.set_postfix({
                        'indexed': stats['vectors_indexed'],
                        'errors': stats['errors']
                    })
                    
            except Exception as e:
                logger.warning(f"Error processing case {case.case_id}: {e}")
                stats['errors'] += 1
                continue
        
        # Index remaining batch
        if current_batch_cases and not dry_run:
            _index_batch(
                store, embedder,
                current_batch_cases, current_batch_texts
            )
            stats['vectors_indexed'] += len(current_batch_cases)
        
        # Save the index
        if not dry_run:
            store.save(index_name)
            logger.info(f"Saved index '{index_name}' with {store.size} vectors")
        
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
        if not dry_run and store.size > 0:
            store.save(index_name)
            logger.info(f"Saved partial index with {store.size} vectors")
    
    stats['end_time'] = datetime.now().isoformat()
    stats['parser_stats'] = parser.stats
    
    return stats


def _index_batch(
    store: FAISSStore,
    embedder: EmbeddingGenerator,
    cases: List[ProcessedCase],
    texts: List[str]
) -> None:
    """
    Embed and index a batch of cases.
    
    LEARNING POINT:
    This is where the magic happens:
    1. Texts → Embeddings (expensive API call)
    2. Embeddings → FAISS (fast)
    """
    # Generate embeddings
    embeddings = embedder.embed_batch(texts)
    
    # Add to FAISS
    store.add_cases(cases, embeddings)


def main():
    """Main entry point."""
    args = parse_args()
    
    logger.info("=" * 60)
    logger.info("CaseMind Case Ingestion")
    logger.info("=" * 60)
    logger.info(f"Input: {args.input}")
    logger.info(f"Index: {args.index}")
    logger.info(f"Batch size: {args.batch_size}")
    logger.info(f"Max cases: {args.max_cases or 'unlimited'}")
    logger.info(f"Resume: {args.resume}")
    logger.info(f"Dry run: {args.dry_run}")
    logger.info("=" * 60)
    
    # Check if Gemini API key is configured
    if not settings.gemini_api_key and not args.dry_run:
        logger.warning(
            "No Gemini API key configured. Embeddings will be dummy vectors. "
            "Set GEMINI_API_KEY in .env for real embeddings."
        )
    
    # Run ingestion
    stats = ingest_cases(
        input_path=args.input,
        index_name=args.index,
        batch_size=args.batch_size,
        max_cases=args.max_cases,
        resume=args.resume,
        dry_run=args.dry_run,
    )
    
    # Print results
    logger.info("=" * 60)
    logger.info("Ingestion Complete")
    logger.info("=" * 60)
    logger.info(f"Cases parsed: {stats['cases_parsed']}")
    logger.info(f"Chunks created: {stats['chunks_created']}")
    logger.info(f"Vectors indexed: {stats['vectors_indexed']}")
    logger.info(f"Errors: {stats['errors']}")
    logger.info(f"Parser stats: {stats['parser_stats']}")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()

