"""
CaseMind Demo Script
=====================

This script demonstrates the core functionality of CaseMind.
Run this after ingesting some cases to see the system in action.

LEARNING POINT (RAG - End-to-End Demo):
This script shows:
1. How to search for cases (semantic search)
2. How to apply filters (hybrid search)
3. How to summarize results
4. How to generate document drafts

USAGE:
    # Make sure you've ingested cases first:
    python scripts/ingest_cases.py --input data/raw/sample_cases.json --index demo_index
    
    # Then run the demo:
    python scripts/demo.py
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from casemind.research.search import CaseSearcher
from casemind.research.summarizer import CaseSummarizer
from casemind.drafting.rag_pipeline import DraftingPipeline
from casemind.drafting.templates import DocumentType, list_templates


def demo_search():
    """Demonstrate case search functionality."""
    print("\n" + "=" * 60)
    print("DEMO: LEGAL RESEARCH & SEMANTIC SEARCH")
    print("=" * 60)
    
    try:
        # Load the searcher
        searcher = CaseSearcher.from_index("demo_index")
        print(f"✓ Loaded index with {searcher.store.size} vectors")
        
        # Demo 1: Simple semantic search
        print("\n--- Search: 'right to fair trial' ---")
        results = searcher.search("right to fair trial", top_k=3)
        
        for i, result in enumerate(results, 1):
            print(f"\n{i}. {result.title}")
            print(f"   Score: {result.score:.3f}")
            print(f"   Court: {result.metadata.court}")
            print(f"   Snippet: {result.snippet[:100]}...")
        
        # Demo 2: Search with filter
        print("\n\n--- Search: 'constitutional petition' (Supreme Court only) ---")
        results = searcher.search(
            "constitutional petition",
            top_k=3,
            filters={"court_type": "Supreme Court of Pakistan"}
        )
        
        for i, result in enumerate(results, 1):
            print(f"\n{i}. {result.title}")
            print(f"   Score: {result.score:.3f}")
            print(f"   Court: {result.metadata.court}")
        
        # Demo 3: Natural language search
        print("\n\n--- Search: 'cases about employee termination' ---")
        results = searcher.search("employee termination service matters", top_k=3)
        
        for i, result in enumerate(results, 1):
            print(f"\n{i}. {result.title}")
            print(f"   Score: {result.score:.3f}")
            print(f"   Matter: {result.metadata.matter}")
        
    except FileNotFoundError:
        print("✗ Index not found. Please run ingestion first:")
        print("  python scripts/ingest_cases.py --input data/raw/sample_cases.json --index demo_index")


def demo_summarization():
    """Demonstrate case summarization."""
    print("\n" + "=" * 60)
    print("DEMO: CASE SUMMARIZATION")
    print("=" * 60)
    
    try:
        searcher = CaseSearcher.from_index("demo_index")
        summarizer = CaseSummarizer()
        
        # Get a case to summarize
        results = searcher.search("dissolution of marriage khula", top_k=1)
        
        if results:
            result = results[0]
            print(f"\n--- Summarizing: {result.title} ---\n")
            
            summary = summarizer.summarize_result(result)
            print(summary)
        else:
            print("No cases found to summarize")
            
    except FileNotFoundError:
        print("✗ Index not found. Please run ingestion first.")


def demo_drafting():
    """Demonstrate document drafting (template only - no API needed)."""
    print("\n" + "=" * 60)
    print("DEMO: DOCUMENT DRAFTING")
    print("=" * 60)
    
    print("\n--- Available Document Templates ---")
    for template in list_templates():
        print(f"  • {template['type']}: {template['title']}")
    
    print("\n--- Sample Legal Notice Template ---")
    pipeline = DraftingPipeline()
    skeleton = pipeline.generate_from_template_only(
        DocumentType.LEGAL_NOTICE,
        context={}
    )
    print(skeleton[:1500] + "...")  # Print first part
    
    print("\n\n--- Generating Draft (requires API key) ---")
    
    # Sample user facts
    user_facts = """
    My client ABC Trading Company sold goods worth Rs. 500,000 to XYZ Enterprises 
    on 15th January 2024. The payment was due within 30 days as per the agreement.
    
    Despite multiple verbal reminders and written requests, XYZ Enterprises has 
    failed to make payment. The outstanding amount is Rs. 500,000 plus markup 
    at 18% per annum from the due date.
    
    My client wishes to recover the amount through legal proceedings if necessary.
    """
    
    print("User Facts:")
    print(user_facts)
    print("\n[Draft generation requires Gemini API key - configure GEMINI_API_KEY in .env]")


def main():
    """Run all demos."""
    print("\n" + "=" * 60)
    print("CASEMIND - AI LEGAL RESEARCH SYSTEM DEMO")
    print("=" * 60)
    
    # Run demos
    demo_search()
    demo_summarization()
    demo_drafting()
    
    print("\n" + "=" * 60)
    print("DEMO COMPLETE")
    print("=" * 60)
    print("""
Next steps:
1. Ingest your full dataset:
   python scripts/ingest_cases.py --input YOUR_CASES.json --index cases_index

2. Your GEMINI_API_KEY is configured and working!
   (If you hit rate limits, wait 30 seconds - it's the free tier quota)

3. Run the Streamlit app:
   streamlit run app/streamlit_app.py
""")


if __name__ == "__main__":
    main()

