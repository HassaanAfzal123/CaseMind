"""
Test Document Draft Generation
==============================

Run this script to test the drafting feature.
Wait 30 seconds after running demo.py to avoid rate limits.

Usage:
    python scripts/test_draft.py
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from casemind.drafting.rag_pipeline import DraftingPipeline
from casemind.drafting.templates import DocumentType, list_templates


def main():
    print("=" * 60)
    print("CASEMIND - DOCUMENT DRAFT GENERATION TEST")
    print("=" * 60)
    
    # Show available templates
    print("\nAvailable document types:")
    for t in list_templates():
        print(f"  - {t['type']}: {t['title']}")
    
    # Initialize pipeline
    pipeline = DraftingPipeline()
    
    # ============================================
    # EXAMPLE 1: Legal Notice
    # ============================================
    print("\n" + "=" * 60)
    print("GENERATING: Legal Notice")
    print("=" * 60)
    
    legal_notice_facts = """
    My client, Muhammad Hassan, is a shopkeeper in Lahore. 
    He supplied electronic goods worth Rs. 300,000 to Kamran Electronics 
    on 10th November 2025.
    
    The payment terms were 15 days from delivery.
    The goods were delivered and received, acknowledged by signed receipt.
    
    Despite the payment being due on 25th November 2025, and multiple 
    phone calls and WhatsApp messages, Kamran Electronics has not paid.
    
    The outstanding amount is Rs. 300,000. My client demands immediate 
    payment within 15 days, failing which civil suit will be filed.
    """
    
    print("\nUser-provided facts:")
    print(legal_notice_facts)
    
    print("\nGenerating draft... (this calls Gemini API)")
    
    try:
        draft = pipeline.generate(
            document_type=DocumentType.LEGAL_NOTICE,
            user_content=legal_notice_facts,
            additional_context={
                "client_name": "Muhammad Hassan",
                "client_address": "Shop #45, Anarkali Bazaar, Lahore",
                "recipient_name": "Kamran Electronics",
                "recipient_address": "123 Hall Road, Lahore",
            }
        )
        
        print("\n" + "-" * 60)
        print("GENERATED DRAFT:")
        print("-" * 60)
        print(draft)
        
        # Save to file
        output_path = project_root / "data" / "drafts"
        output_path.mkdir(parents=True, exist_ok=True)
        
        with open(output_path / "legal_notice_draft.md", "w", encoding="utf-8") as f:
            f.write(draft)
        print(f"\n✓ Draft saved to: {output_path / 'legal_notice_draft.md'}")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        print("\nIf this is a rate limit error, wait 30 seconds and try again.")


if __name__ == "__main__":
    main()

