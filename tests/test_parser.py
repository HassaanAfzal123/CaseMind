"""
Tests for the case parser module.

LEARNING POINT (Testing RAG Systems):
Testing RAG systems requires:
1. Unit tests for individual components (parser, processor, etc.)
2. Integration tests for the pipeline
3. Quality tests for search relevance

Run with: pytest tests/
"""

import pytest
from pathlib import Path

# Add project root to path
import sys
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from casemind.data.parser import CaseParser
from casemind.data.models import CourtCase


class TestCaseParser:
    """Tests for CaseParser class."""
    
    def test_parser_initialization(self):
        """Test that parser initializes correctly."""
        parser = CaseParser()
        assert parser is not None
        assert len(parser.field_mappings) > 0
    
    def test_parse_single_case(self):
        """Test parsing a single case dictionary."""
        parser = CaseParser()
        
        raw_data = {
            "id": "TEST-001",
            "title": "Test Case Title",
            "court": "Supreme Court of Pakistan",
            "year": 2020,
            "judgment_text": "This is the judgment text for testing purposes."
        }
        
        case = parser._parse_single_case(raw_data)
        
        assert case is not None
        assert case.case_id == "TEST-001"
        assert case.title == "Test Case Title"
        assert case.court == "Supreme Court of Pakistan"
        assert case.year == 2020
    
    def test_field_normalization(self):
        """Test that different field names are normalized correctly."""
        parser = CaseParser()
        
        # Test various field name formats
        raw_data = {
            "caseId": "TEST-002",
            "case_title": "Another Test",
            "courtName": "Lahore High Court",
            "judgment": "Some judgment text here."
        }
        
        normalized = parser._normalize_fields(raw_data)
        
        assert "case_id" in normalized
        assert "title" in normalized
        assert "court" in normalized
        assert "judgment_text" in normalized
    
    def test_generate_case_id(self):
        """Test that case IDs are generated when missing."""
        parser = CaseParser()
        
        raw_data = {
            "title": "Case Without ID",
            "court": "Test Court",
            "year": 2021
        }
        
        case_id = parser._generate_case_id(raw_data)
        
        assert case_id is not None
        assert case_id.startswith("case_")
        assert len(case_id) > 10
    
    def test_parse_sample_file(self):
        """Test parsing the sample cases file."""
        sample_file = project_root / "data" / "raw" / "sample_cases.json"
        
        if not sample_file.exists():
            pytest.skip("Sample file not found")
        
        parser = CaseParser()
        cases = list(parser.parse_file(sample_file))
        
        assert len(cases) > 0
        assert all(isinstance(c, CourtCase) for c in cases)
        
        # Check stats
        stats = parser.stats
        assert stats['total'] > 0
        assert stats['success'] + stats['partial'] + stats['failed'] == stats['total']


class TestCourtCase:
    """Tests for CourtCase model."""
    
    def test_court_type_standardization(self):
        """Test that court names are standardized correctly."""
        case = CourtCase(
            case_id="TEST-003",
            court="lahore high court"
        )
        
        metadata = case.to_metadata()
        
        from casemind.data.models import CourtType
        assert metadata.court_type == CourtType.HIGH_COURT_LAHORE
    
    def test_has_judgment_text(self):
        """Test the has_judgment_text property."""
        case_with_text = CourtCase(
            case_id="TEST-004",
            judgment_text="A" * 200
        )
        
        case_without_text = CourtCase(
            case_id="TEST-005",
            judgment_text=""
        )
        
        assert case_with_text.has_judgment_text is True
        assert case_without_text.has_judgment_text is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

