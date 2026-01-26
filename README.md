# CaseMind: AI-Assisted Pakistani Legal Research System

## Overview
CaseMind is a Retrieval-Augmented Generation (RAG) system for Pakistani case law research and legal document drafting.

## Features
1. **Legal Research & Precedent Discovery** - Semantic search across 500k+ Pakistani court cases
2. **First-Draft Document Generation** - AI-assisted drafting from user-provided facts

## Project Structure
```
CaseMind/
├── casemind/                    # Main package
│   ├── __init__.py
│   ├── config.py                # Configuration management
│   │
│   ├── data/                    # Data layer (parsing, models)
│   │   ├── __init__.py
│   │   ├── models.py            # Pydantic models for cases
│   │   ├── parser.py            # JSON parsing & normalization
│   │   └── text_processor.py    # Text preparation for embeddings
│   │
│   ├── vectorstore/             # Vector database layer
│   │   ├── __init__.py
│   │   ├── embeddings.py        # Embedding generation
│   │   └── faiss_store.py       # FAISS index management
│   │
│   ├── research/                # Legal research feature
│   │   ├── __init__.py
│   │   ├── search.py            # Semantic search logic
│   │   └── summarizer.py        # Case summarization
│   │
│   └── drafting/                # Document drafting feature
│       ├── __init__.py
│       ├── rag_pipeline.py      # RAG for user documents
│       └── templates.py         # Legal document templates
│
├── scripts/                     # CLI scripts for data processing
│   ├── ingest_cases.py          # Bulk case ingestion
│   └── build_index.py           # Build FAISS index
│
├── app/                         # Streamlit demo UI (thin layer)
│   └── streamlit_app.py
│
├── tests/                       # Unit tests
├── data/                        # Data storage (gitignored)
│   ├── raw/                     # Raw JSON files
│   ├── processed/               # Normalized cases
│   └── indices/                 # FAISS indices
│
├── requirements.txt
├── .env.example
└── README.md
```

## RAG Architecture (Learning Guide)

### What is RAG?
Retrieval-Augmented Generation combines:
1. **Retrieval**: Finding relevant documents using vector similarity
2. **Augmentation**: Adding retrieved context to the prompt
3. **Generation**: Using an LLM to generate answers with that context

### Our RAG Pipeline:
```
[User Query] 
    ↓
[Embed Query] → Vector representation
    ↓
[FAISS Search] → Find similar case vectors
    ↓
[Retrieve Cases] → Get full case text/metadata
    ↓
[Augment Prompt] → Combine query + retrieved context
    ↓
[LLM Generation] → Generate response with citations
```

## Setup
```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Create .env file with your Gemini API key
# Get your key from: https://aistudio.google.com/app/apikey
echo GEMINI_API_KEY=your-key-here > .env
```

## Tech Stack
- **Python 3.10+**
- **FAISS** - Vector similarity search
- **Google Gemini API** - Embeddings (text-embedding-004) & Generation (gemini-2.0-flash)
- **Pydantic** - Data validation
- **Streamlit** - Demo UI (temporary)

## Important Notes
- This system generates FIRST DRAFTS only, not legal advice
- Cases without judgment text are handled gracefully
- All AI logic lives in the backend, UI is a thin display layer

