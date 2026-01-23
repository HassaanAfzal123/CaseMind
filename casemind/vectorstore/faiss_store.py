"""
FAISS Vector Store for CaseMind
================================

This module manages the FAISS index for similarity search.

LEARNING POINT (RAG - Vector Database):
FAISS is a library for efficient similarity search, not a full database.
We need to manage:
1. The FAISS index (stores vectors)
2. Metadata mapping (vector ID → case data)
3. Persistence (saving/loading to disk)

FAISS INDEX TYPES:
- IndexFlatL2: Exact search, L2 distance (slowest, most accurate)
- IndexFlatIP: Exact search, Inner Product (for normalized vectors)
- IndexIVFFlat: Approximate search, faster for large datasets
- IndexHNSW: Approximate search, good quality/speed tradeoff

We use IndexFlatIP for exact search with normalized vectors.
For 500k cases, this is still fast enough. For millions, consider IVF or HNSW.
"""

import logging
import pickle
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Any
import numpy as np

try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False
    
from casemind.config import settings
from casemind.data.models import ProcessedCase, CaseSearchResult, CaseMetadata

logger = logging.getLogger(__name__)


class FAISSStore:
    """
    FAISS-based vector store for case embeddings.
    
    LEARNING POINT (RAG - Index Architecture):
    Our index structure:
    
    FAISS Index:
    - Stores vectors (numpy arrays)
    - Uses integer IDs (0, 1, 2, ...)
    
    ID Mapping:
    - Maps integer ID → chunk_id (string)
    - Allows retrieval of case data
    
    Metadata Store:
    - Maps chunk_id → ProcessedCase data
    - Used for filtering and display
    
    USAGE:
        store = FAISSStore()
        
        # Add cases
        store.add_cases(processed_cases, embeddings)
        
        # Search
        results = store.search(query_embedding, top_k=10)
        
        # Save/Load
        store.save("my_index")
        store = FAISSStore.load("my_index")
    """
    
    def __init__(self, dimension: int = None, index_type: str = "flat"):
        """
        Initialize the FAISS store.
        
        Args:
            dimension: Embedding dimension (default from settings)
            index_type: Type of index ("flat" for exact, "ivf" for approximate)
        """
        if not FAISS_AVAILABLE:
            raise ImportError("FAISS is not installed. Run: pip install faiss-cpu")
        
        self.dimension = dimension or settings.embedding_dimension
        self.index_type = index_type
        
        # Initialize FAISS index
        # LEARNING POINT: IndexFlatIP uses inner product (dot product)
        # For normalized vectors, this is equivalent to cosine similarity
        self.index = faiss.IndexFlatIP(self.dimension)
        
        # ID mapping: integer ID → chunk_id
        self.id_to_chunk: Dict[int, str] = {}
        self.chunk_to_id: Dict[str, int] = {}
        
        # Metadata storage: chunk_id → case data
        self.metadata_store: Dict[str, Dict[str, Any]] = {}
        
        # Counter for assigning IDs
        self._next_id = 0
    
    @property
    def size(self) -> int:
        """Number of vectors in the index."""
        return self.index.ntotal
    
    def add_cases(
        self,
        cases: List[ProcessedCase],
        embeddings: np.ndarray
    ) -> List[str]:
        """
        Add processed cases to the index.
        
        LEARNING POINT:
        Adding to FAISS is simple, but you must:
        1. Normalize vectors (for cosine similarity)
        2. Track ID mappings (FAISS uses integers)
        3. Store metadata separately (FAISS only stores vectors)
        
        Args:
            cases: List of ProcessedCase objects
            embeddings: Numpy array of shape (len(cases), dimension)
            
        Returns:
            List of chunk_ids that were added
        """
        if len(cases) != len(embeddings):
            raise ValueError(f"Mismatch: {len(cases)} cases, {len(embeddings)} embeddings")
        
        if len(cases) == 0:
            return []
        
        # Normalize embeddings for cosine similarity
        # LEARNING POINT: Inner product of normalized vectors = cosine similarity
        embeddings = self._normalize(embeddings)
        
        # Assign IDs and store metadata
        added_ids = []
        for case in cases:
            chunk_id = case.chunk_id
            
            # Skip duplicates
            if chunk_id in self.chunk_to_id:
                logger.warning(f"Duplicate chunk_id: {chunk_id}")
                continue
            
            int_id = self._next_id
            self._next_id += 1
            
            self.id_to_chunk[int_id] = chunk_id
            self.chunk_to_id[chunk_id] = int_id
            
            # Store metadata
            self.metadata_store[chunk_id] = {
                'case_id': case.case_id,
                'chunk_id': case.chunk_id,
                'chunk_index': case.chunk_index,
                'total_chunks': case.total_chunks,
                'display_title': case.display_title,
                'display_snippet': case.display_snippet,
                'searchable_text': case.searchable_text,
                'metadata': case.metadata.model_dump(),
            }
            
            added_ids.append(chunk_id)
        
        # Add to FAISS index
        self.index.add(embeddings)
        
        logger.info(f"Added {len(added_ids)} vectors. Total: {self.size}")
        return added_ids
    
    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int = None,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[CaseSearchResult]:
        """
        Search for similar cases.
        
        LEARNING POINT (RAG - Retrieval):
        This is the RETRIEVAL step of RAG:
        1. Query embedding → find similar vectors
        2. Get case data from metadata store
        3. Apply filters (post-filtering or pre-filtering)
        4. Return ranked results
        
        Note: FAISS doesn't support filtered search natively.
        We either:
        - Post-filter: Search more, then filter (what we do here)
        - Pre-filter: Build filtered index beforehand (more complex)
        
        Args:
            query_embedding: Query vector
            top_k: Number of results to return
            filters: Metadata filters (e.g., {"court": "Supreme Court"})
            
        Returns:
            List of CaseSearchResult objects
        """
        top_k = top_k or settings.default_top_k
        
        if self.size == 0:
            logger.warning("Empty index, no results")
            return []
        
        # Normalize query
        query_embedding = self._normalize(query_embedding.reshape(1, -1))
        
        # Search more than top_k if we have filters (post-filtering)
        search_k = top_k * 3 if filters else top_k
        search_k = min(search_k, self.size)  # Can't search more than we have
        
        # FAISS search
        # Returns: distances (similarity scores), indices (integer IDs)
        distances, indices = self.index.search(query_embedding, search_k)
        
        # Build results
        results = []
        for score, int_id in zip(distances[0], indices[0]):
            if int_id == -1:  # FAISS returns -1 for not found
                continue
            
            chunk_id = self.id_to_chunk.get(int_id)
            if not chunk_id:
                continue
            
            case_data = self.metadata_store.get(chunk_id)
            if not case_data:
                continue
            
            # Apply filters
            if filters and not self._matches_filters(case_data, filters):
                continue
            
            # Build result
            result = CaseSearchResult(
                case_id=case_data['case_id'],
                chunk_id=case_data['chunk_id'],
                title=case_data['display_title'],
                snippet=case_data['display_snippet'],
                score=float(score),
                metadata=CaseMetadata(**case_data['metadata']),
                full_text=case_data['searchable_text'],
            )
            results.append(result)
            
            # Stop when we have enough
            if len(results) >= top_k:
                break
        
        return results
    
    def _matches_filters(self, case_data: Dict, filters: Dict[str, Any]) -> bool:
        """
        Check if case matches all filters.
        
        LEARNING POINT:
        Metadata filtering is crucial for precision. Users often want:
        - Cases from a specific court
        - Cases from a specific year range
        - Cases about a specific matter
        """
        metadata = case_data.get('metadata', {})
        
        for key, value in filters.items():
            case_value = metadata.get(key)
            
            # Handle different filter types
            if isinstance(value, list):
                # Any match
                if case_value not in value:
                    return False
            elif isinstance(value, dict):
                # Range filter (e.g., {"year": {"min": 2010, "max": 2020}})
                if 'min' in value and case_value < value['min']:
                    return False
                if 'max' in value and case_value > value['max']:
                    return False
            else:
                # Exact match (case-insensitive for strings)
                if isinstance(value, str) and isinstance(case_value, str):
                    if value.lower() != case_value.lower():
                        return False
                elif case_value != value:
                    return False
        
        return True
    
    def _normalize(self, vectors: np.ndarray) -> np.ndarray:
        """
        Normalize vectors to unit length.
        
        LEARNING POINT:
        Normalization is important because:
        1. Inner product of normalized vectors = cosine similarity
        2. Cosine similarity is more robust than L2 for text
        3. All vectors become comparable regardless of length
        """
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms = np.maximum(norms, 1e-10)  # Avoid division by zero
        return vectors / norms
    
    def save(self, name: str, directory: Path = None) -> Path:
        """
        Save the index and metadata to disk.
        
        LEARNING POINT:
        FAISS indices are saved separately from metadata.
        We save three files:
        1. {name}.faiss - The FAISS index
        2. {name}_ids.pkl - ID mappings
        3. {name}_meta.pkl - Case metadata
        
        Args:
            name: Name for the saved files
            directory: Directory to save to (default from settings)
            
        Returns:
            Path to the saved directory
        """
        directory = directory or settings.index_dir
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        
        # Save FAISS index
        faiss_path = directory / f"{name}.faiss"
        faiss.write_index(self.index, str(faiss_path))
        
        # Save ID mappings
        ids_path = directory / f"{name}_ids.pkl"
        with open(ids_path, 'wb') as f:
            pickle.dump({
                'id_to_chunk': self.id_to_chunk,
                'chunk_to_id': self.chunk_to_id,
                'next_id': self._next_id,
            }, f)
        
        # Save metadata
        meta_path = directory / f"{name}_meta.pkl"
        with open(meta_path, 'wb') as f:
            pickle.dump(self.metadata_store, f)
        
        logger.info(f"Saved index to {directory}")
        return directory
    
    @classmethod
    def load(cls, name: str, directory: Path = None) -> "FAISSStore":
        """
        Load a saved index from disk.
        
        Args:
            name: Name of the saved files
            directory: Directory to load from (default from settings)
            
        Returns:
            FAISSStore instance
        """
        directory = directory or settings.index_dir
        directory = Path(directory)
        
        # Load FAISS index
        faiss_path = directory / f"{name}.faiss"
        if not faiss_path.exists():
            raise FileNotFoundError(f"Index not found: {faiss_path}")
        
        index = faiss.read_index(str(faiss_path))
        
        # Create store instance
        store = cls(dimension=index.d)
        store.index = index
        
        # Load ID mappings
        ids_path = directory / f"{name}_ids.pkl"
        with open(ids_path, 'rb') as f:
            ids_data = pickle.load(f)
            store.id_to_chunk = ids_data['id_to_chunk']
            store.chunk_to_id = ids_data['chunk_to_id']
            store._next_id = ids_data['next_id']
        
        # Load metadata
        meta_path = directory / f"{name}_meta.pkl"
        with open(meta_path, 'rb') as f:
            store.metadata_store = pickle.load(f)
        
        logger.info(f"Loaded index from {directory} ({store.size} vectors)")
        return store
    
    def get_case_by_id(self, case_id: str) -> Optional[Dict[str, Any]]:
        """Get all chunks for a case by case_id."""
        chunks = []
        for chunk_id, data in self.metadata_store.items():
            if data['case_id'] == case_id:
                chunks.append(data)
        
        if not chunks:
            return None
        
        # Sort by chunk index
        chunks.sort(key=lambda x: x['chunk_index'])
        return chunks

