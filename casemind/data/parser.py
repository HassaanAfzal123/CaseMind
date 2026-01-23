"""
JSON Case Parser and Normalizer
================================

This module handles parsing raw JSON case files and normalizing them
into our standardized CourtCase model.

LEARNING POINT (RAG - Data Ingestion):
Data ingestion is often the most time-consuming part of building a RAG system.
Real-world data is messy, and you need to handle:
1. Missing fields
2. Inconsistent formats
3. Encoding issues
4. Large file sizes (500k cases!)

DESIGN DECISIONS:
1. Use orjson for speed (critical with 500k cases)
2. Graceful degradation - partial data is better than no data
3. Generate IDs if missing
4. Log problems but don't crash
"""

import hashlib
import logging
from pathlib import Path
from typing import Iterator, List, Dict, Any, Optional, Union
from datetime import datetime

try:
    import orjson as json
    USING_ORJSON = True
except ImportError:
    import json
    USING_ORJSON = False

from pydantic import ValidationError

from casemind.data.models import CourtCase

# Set up logging
logger = logging.getLogger(__name__)


class CaseParser:
    """
    Parser for Pakistani court case JSON files.
    
    USAGE:
        parser = CaseParser()
        
        # Parse single file
        cases = parser.parse_file("cases.json")
        
        # Parse directory
        for case in parser.parse_directory("data/raw"):
            process(case)
    
    LEARNING POINT:
    Using an iterator (yield) instead of returning a list because:
    1. Memory efficient - don't load 500k cases into RAM
    2. Can start processing while still reading
    3. Graceful handling of partial failures
    """
    
    # Common field name mappings from various JSON formats
    # LEARNING POINT: Real-world data has inconsistent field names
    # This mapping normalizes them to our schema
    FIELD_MAPPINGS = {
        # Case ID variations
        'id': 'case_id',
        '_id': 'case_id',
        'caseId': 'case_id',
        'case_id': 'case_id',
        'CaseID': 'case_id',
        
        # Title variations
        'title': 'title',
        'case_title': 'title',
        'caseTitle': 'title',
        'name': 'title',
        
        # Case number variations
        'case_number': 'case_number',
        'caseNumber': 'case_number',
        'case_no': 'case_number',
        'caseNo': 'case_number',
        
        # Court variations
        'court': 'court',
        'court_name': 'court',
        'courtName': 'court',
        
        # Bench/Judge variations
        'bench': 'bench',
        'judges': 'bench',
        'judge': 'bench',
        'coram': 'bench',
        
        # Year variations
        'year': 'year',
        'judgment_year': 'year',
        'decision_year': 'year',
        
        # Decision date variations
        'decision_date': 'decision_date',
        'decisionDate': 'decision_date',
        'judgment_date': 'decision_date',
        'date_of_judgment': 'decision_date',
        'date': 'decision_date',
        
        # Matter type variations
        'matter': 'matter',
        'case_type': 'matter',
        'caseType': 'matter',
        'matter_type': 'matter',
        
        # Status variations
        'status': 'status',
        'case_status': 'status',
        'disposition': 'status',
        
        # Party variations
        'petitioner': 'petitioner',
        'appellant': 'petitioner',
        'plaintiff': 'petitioner',
        'respondent': 'respondent',
        'defendant': 'respondent',
        'parties': 'parties',
        
        # Content variations
        'judgment': 'judgment_text',
        'judgment_text': 'judgment_text',
        'judgmentText': 'judgment_text',
        'full_text': 'judgment_text',
        'content': 'judgment_text',
        'text': 'judgment_text',
        
        # Headnotes variations
        'headnotes': 'headnotes',
        'head_notes': 'headnotes',
        'summary': 'headnotes',
        
        # Citation variations
        'citation': 'citation',
        'cite': 'citation',
        'reference': 'citation',
    }
    
    def __init__(self, field_mappings: Optional[Dict[str, str]] = None):
        """
        Initialize parser with optional custom field mappings.
        
        Args:
            field_mappings: Custom mappings from source fields to CourtCase fields
        """
        self.field_mappings = {**self.FIELD_MAPPINGS}
        if field_mappings:
            self.field_mappings.update(field_mappings)
        
        self._parse_stats = {
            'total': 0,
            'success': 0,
            'partial': 0,  # Parsed but missing key fields
            'failed': 0,
        }
    
    @property
    def stats(self) -> Dict[str, int]:
        """Get parsing statistics."""
        return self._parse_stats.copy()
    
    def reset_stats(self) -> None:
        """Reset parsing statistics."""
        self._parse_stats = {'total': 0, 'success': 0, 'partial': 0, 'failed': 0}
    
    def parse_file(self, file_path: Union[str, Path]) -> Iterator[CourtCase]:
        """
        Parse a JSON file containing case data.
        
        LEARNING POINT:
        JSON files can have different structures:
        1. Array of cases: [{case1}, {case2}, ...]
        2. Object with cases array: {"cases": [{case1}, ...]}
        3. JSONL format: one JSON object per line
        
        This method handles all three.
        
        Args:
            file_path: Path to JSON file
            
        Yields:
            CourtCase objects
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            logger.error(f"File not found: {file_path}")
            return
        
        logger.info(f"Parsing file: {file_path}")
        
        try:
            # Check if it's JSONL (line-delimited JSON)
            if file_path.suffix.lower() == '.jsonl':
                yield from self._parse_jsonl(file_path)
            else:
                yield from self._parse_json(file_path)
                
        except Exception as e:
            logger.error(f"Error parsing file {file_path}: {e}")
    
    def _parse_json(self, file_path: Path) -> Iterator[CourtCase]:
        """Parse standard JSON file."""
        with open(file_path, 'rb' if USING_ORJSON else 'r', 
                  encoding=None if USING_ORJSON else 'utf-8') as f:
            content = f.read()
        
        if USING_ORJSON:
            data = json.loads(content)
        else:
            data = json.loads(content if isinstance(content, str) else content.decode('utf-8'))
        
        # Handle different JSON structures
        if isinstance(data, list):
            # Array of cases
            cases_data = data
        elif isinstance(data, dict):
            # Object - look for common array field names
            for key in ['cases', 'data', 'records', 'items', 'results']:
                if key in data and isinstance(data[key], list):
                    cases_data = data[key]
                    break
            else:
                # Single case object
                cases_data = [data]
        else:
            logger.error(f"Unexpected JSON structure in {file_path}")
            return
        
        for raw_case in cases_data:
            case = self._parse_single_case(raw_case)
            if case:
                yield case
    
    def _parse_jsonl(self, file_path: Path) -> Iterator[CourtCase]:
        """
        Parse JSONL (JSON Lines) file.
        
        LEARNING POINT:
        JSONL is often better for large datasets because:
        1. Can process line by line (low memory)
        2. Partial file corruption doesn't lose everything
        3. Easy to append new records
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                
                try:
                    if USING_ORJSON:
                        raw_case = json.loads(line.encode('utf-8'))
                    else:
                        raw_case = json.loads(line)
                    
                    case = self._parse_single_case(raw_case)
                    if case:
                        yield case
                        
                except json.JSONDecodeError as e:
                    logger.warning(f"Invalid JSON at line {line_num}: {e}")
                    self._parse_stats['failed'] += 1
    
    def _parse_single_case(self, raw_data: Dict[str, Any]) -> Optional[CourtCase]:
        """
        Parse a single case dictionary into a CourtCase object.
        
        LEARNING POINT (RAG - Data Quality):
        This is where data quality is determined. We:
        1. Normalize field names
        2. Generate missing IDs
        3. Preserve unknown fields
        4. Log quality issues
        """
        self._parse_stats['total'] += 1
        
        try:
            # Step 1: Normalize field names
            normalized = self._normalize_fields(raw_data)
            
            # Step 2: Ensure we have a case_id
            if 'case_id' not in normalized or not normalized['case_id']:
                normalized['case_id'] = self._generate_case_id(normalized)
            
            # Step 3: Extract known fields, put rest in extra_fields
            known_fields = set(CourtCase.model_fields.keys())
            extra = {}
            case_data = {}
            
            for key, value in normalized.items():
                if key in known_fields:
                    case_data[key] = value
                elif key != 'extra_fields':
                    extra[key] = value
            
            case_data['extra_fields'] = extra
            
            # Step 4: Create and validate the CourtCase
            case = CourtCase(**case_data)
            
            # Step 5: Track quality
            if case.has_judgment_text:
                self._parse_stats['success'] += 1
            else:
                self._parse_stats['partial'] += 1
                logger.debug(f"Case {case.case_id} has no judgment text")
            
            return case
            
        except ValidationError as e:
            logger.warning(f"Validation error for case: {e}")
            self._parse_stats['failed'] += 1
            return None
        except Exception as e:
            logger.warning(f"Error parsing case: {e}")
            self._parse_stats['failed'] += 1
            return None
    
    def _normalize_fields(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize field names using the mapping table.
        
        LEARNING POINT:
        Case-insensitive matching and multiple source names
        mapping to a single target name handles real-world variability.
        """
        normalized = {}
        
        for source_key, value in raw_data.items():
            # Check if this key maps to a known field
            target_key = self.field_mappings.get(source_key)
            
            if target_key is None:
                # Try case-insensitive match
                source_lower = source_key.lower()
                target_key = self.field_mappings.get(source_lower)
            
            if target_key:
                # Don't overwrite if we already have a value
                if target_key not in normalized or normalized[target_key] is None:
                    normalized[target_key] = value
            else:
                # Unknown field - preserve it
                normalized[source_key] = value
        
        return normalized
    
    def _generate_case_id(self, data: Dict[str, Any]) -> str:
        """
        Generate a deterministic case ID from available data.
        
        LEARNING POINT:
        Deterministic IDs (hash-based) are important because:
        1. Same case always gets same ID (idempotent processing)
        2. Can detect duplicates
        3. No need for external ID generator
        """
        # Build a string from identifying fields
        id_components = []
        
        for field in ['title', 'case_number', 'court', 'year', 'petitioner']:
            if field in data and data[field]:
                id_components.append(str(data[field]))
        
        if not id_components:
            # Fallback: use timestamp and content hash
            id_components.append(datetime.now().isoformat())
            if 'judgment_text' in data and data['judgment_text']:
                id_components.append(data['judgment_text'][:100])
        
        # Create hash
        id_string = '|'.join(id_components)
        hash_value = hashlib.sha256(id_string.encode('utf-8')).hexdigest()
        
        return f"case_{hash_value[:16]}"
    
    def parse_directory(self, 
                        directory: Union[str, Path],
                        pattern: str = "*.json") -> Iterator[CourtCase]:
        """
        Parse all JSON files in a directory.
        
        Args:
            directory: Directory path
            pattern: Glob pattern for files (default: *.json)
            
        Yields:
            CourtCase objects from all files
        """
        directory = Path(directory)
        
        if not directory.exists():
            logger.error(f"Directory not found: {directory}")
            return
        
        # Find all matching files
        files = list(directory.glob(pattern))
        files.extend(directory.glob("*.jsonl"))  # Also include JSONL
        
        logger.info(f"Found {len(files)} files in {directory}")
        
        for file_path in sorted(files):
            yield from self.parse_file(file_path)
        
        # Log final statistics
        logger.info(f"Parsing complete. Stats: {self.stats}")


# Convenience function for simple usage
def parse_cases(source: Union[str, Path]) -> Iterator[CourtCase]:
    """
    Parse cases from a file or directory.
    
    USAGE:
        from casemind.data.parser import parse_cases
        
        for case in parse_cases("data/raw/cases.json"):
            print(case.title)
    """
    parser = CaseParser()
    source = Path(source)
    
    if source.is_file():
        yield from parser.parse_file(source)
    elif source.is_dir():
        yield from parser.parse_directory(source)
    else:
        raise ValueError(f"Source not found: {source}")

