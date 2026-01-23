"""
CaseMind Streamlit Demo UI
===========================

This is a THIN demo interface for CaseMind.
All AI/business logic is in the casemind package.

LEARNING POINT (Architecture):
The UI layer should be DUMB:
- No business logic here
- Just handles user input and displays results
- Easy to replace (Streamlit → React)

The backend (casemind package) can be:
- Called from this Streamlit app
- Wrapped in a FastAPI for React frontend
- Used directly in scripts
"""

import streamlit as st
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Import backend modules
from casemind.research.search import CaseSearcher
from casemind.research.summarizer import CaseSummarizer
from casemind.drafting.rag_pipeline import DraftingPipeline
from casemind.drafting.templates import DocumentType, list_templates


# Page config
st.set_page_config(
    page_title="CaseMind - Pakistani Legal Research",
    page_icon="⚖️",
    layout="wide"
)

# Custom CSS for better aesthetics
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1E3A5F;
        text-align: center;
        margin-bottom: 2rem;
    }
    .feature-card {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .disclaimer {
        background-color: #fff3cd;
        border: 1px solid #ffc107;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .result-card {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #1E3A5F;
        margin: 0.5rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables."""
    if 'searcher' not in st.session_state:
        st.session_state.searcher = None
    if 'summarizer' not in st.session_state:
        st.session_state.summarizer = CaseSummarizer()
    if 'search_results' not in st.session_state:
        st.session_state.search_results = []


def load_index(index_name: str = "demo_index"):
    """Load the FAISS index."""
    try:
        st.session_state.searcher = CaseSearcher.from_index(index_name)
        return True
    except FileNotFoundError:
        return False


def render_header():
    """Render the app header."""
    st.markdown('<h1 class="main-header">⚖️ CaseMind</h1>', unsafe_allow_html=True)
    st.markdown("""
    <p style="text-align: center; color: #666; font-size: 1.2rem;">
        AI-Assisted Pakistani Legal Research System
    </p>
    """, unsafe_allow_html=True)


def render_disclaimer():
    """Render the legal disclaimer."""
    st.markdown("""
    <div class="disclaimer">
        <strong>⚠️ Disclaimer:</strong> This system provides research assistance and first drafts only. 
        It does NOT constitute legal advice. All outputs should be reviewed by a qualified legal professional.
    </div>
    """, unsafe_allow_html=True)


def render_research_tab():
    """Render the Legal Research tab."""
    st.header("🔍 Legal Research & Precedent Discovery")
    
    # Check if index is loaded
    if st.session_state.searcher is None:
        st.warning("No case index loaded. Please ensure cases have been ingested.")
        
        col1, col2 = st.columns([3, 1])
        with col1:
            index_name = st.text_input("Index name:", value="demo_index")
        with col2:
            st.write("")  # Spacing
            st.write("")  # Spacing
            if st.button("Load Index"):
                with st.spinner("Loading..."):
                    if load_index(index_name):
                        st.success(f"Loaded index with {st.session_state.searcher.store.size} vectors!")
                        st.rerun()
                    else:
                        st.error("Index not found. Please run ingestion script first.")
        return
    
    st.success(f"✓ Index loaded: {st.session_state.searcher.store.size} case chunks")
    
    # Search interface
    st.subheader("Search Cases")
    
    query = st.text_input(
        "Enter your search query:",
        placeholder="e.g., right to fair trial, constitutional petition, land dispute..."
    )
    
    # Filters
    with st.expander("Advanced Filters"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            court_filter = st.selectbox(
                "Court:",
                ["All Courts", "Supreme Court", "Lahore High Court", 
                 "Sindh High Court", "Islamabad High Court"]
            )
        
        with col2:
            year_from = st.number_input("Year from:", min_value=1947, max_value=2030, value=2010)
        
        with col3:
            year_to = st.number_input("Year to:", min_value=1947, max_value=2030, value=2024)
    
    top_k = st.slider("Number of results:", min_value=1, max_value=20, value=5)
    
    if st.button("Search", type="primary"):
        if query:
            with st.spinner("Searching..."):
                # Build filters
                filters = {}
                if court_filter != "All Courts":
                    # Map display name to court name in data
                    court_map = {
                        "Supreme Court": "Supreme Court of Pakistan",
                        "Lahore High Court": "Lahore High Court",
                        "Sindh High Court": "Sindh High Court",
                        "Islamabad High Court": "Islamabad High Court",
                    }
                    filters["court"] = court_map.get(court_filter, court_filter)
                
                if year_from and year_to:
                    filters["year"] = {"min": year_from, "max": year_to}
                
                # Search
                results = st.session_state.searcher.search(
                    query, 
                    top_k=top_k,
                    filters=filters if filters else None
                )
                st.session_state.search_results = results
        else:
            st.warning("Please enter a search query")
    
    # Display results
    if st.session_state.search_results:
        st.subheader(f"Results ({len(st.session_state.search_results)} found)")
        
        for i, result in enumerate(st.session_state.search_results):
            with st.container():
                st.markdown(f"""
                <div class="result-card">
                    <h4>{i+1}. {result.title}</h4>
                    <p><strong>Score:</strong> {result.score:.3f} | 
                       <strong>Court:</strong> {result.metadata.court or 'N/A'} |
                       <strong>Year:</strong> {result.metadata.year or 'N/A'}</p>
                    <p>{result.snippet}</p>
                </div>
                """, unsafe_allow_html=True)
                
                col1, col2 = st.columns([1, 4])
                with col1:
                    if st.button(f"Summarize", key=f"sum_{i}"):
                        with st.spinner("Generating summary..."):
                            summary = st.session_state.summarizer.summarize_result(result)
                            st.markdown("**Summary:**")
                            st.markdown(summary)
                with col2:
                    with st.expander("View full text"):
                        st.text(result.full_text)


def render_drafting_tab():
    """Render the Document Drafting tab."""
    st.header("📝 First-Draft Document Generation")
    
    render_disclaimer()
    
    st.info("""
    **How this works:**
    1. Select a document type
    2. Enter YOUR facts and details
    3. The system generates a first draft based on YOUR content
    
    ⚠️ This does NOT use cases from the database - only your provided information.
    """)
    
    # Document type selection
    templates = list_templates()
    doc_type_options = {t['title']: t['type'] for t in templates}
    
    selected_title = st.selectbox(
        "Document Type:",
        options=list(doc_type_options.keys())
    )
    selected_type = doc_type_options[selected_title]
    
    # User facts input
    st.subheader("Enter Your Facts")
    
    user_facts = st.text_area(
        "Describe the facts of your case:",
        height=200,
        placeholder="""Enter the relevant facts here. For example:
        
- Who are the parties involved?
- What happened and when?
- What is the dispute about?
- What relief is being sought?

Be specific and include dates, amounts, and names where relevant."""
    )
    
    # Additional details
    st.subheader("Additional Details")
    
    col1, col2 = st.columns(2)
    with col1:
        petitioner_name = st.text_input("Petitioner/Client Name:")
        petitioner_address = st.text_input("Petitioner Address:")
    
    with col2:
        respondent_name = st.text_input("Respondent Name:")
        respondent_address = st.text_input("Respondent Address:")
    
    # Generate button
    if st.button("Generate First Draft", type="primary"):
        if not user_facts:
            st.error("Please enter the facts of your case")
        else:
            with st.spinner("Generating draft..."):
                pipeline = DraftingPipeline()
                
                context = {
                    "petitioner_name": petitioner_name or "[PETITIONER NAME]",
                    "petitioner_address": petitioner_address or "[ADDRESS]",
                    "respondent_name": respondent_name or "[RESPONDENT NAME]",
                    "respondent_address": respondent_address or "[ADDRESS]",
                }
                
                try:
                    draft = pipeline.generate(
                        document_type=DocumentType(selected_type),
                        user_content=user_facts,
                        additional_context=context
                    )
                    
                    st.subheader("Generated First Draft")
                    st.markdown(draft)
                    
                    # Download button
                    st.download_button(
                        label="Download Draft",
                        data=draft,
                        file_name=f"{selected_type}_draft.md",
                        mime="text/markdown"
                    )
                    
                except Exception as e:
                    st.error(f"Error generating draft: {e}")
                    st.info("Make sure your OpenAI API key is configured in the .env file")


def render_about_tab():
    """Render the About tab."""
    st.header("ℹ️ About CaseMind")
    
    st.markdown("""
    ### What is CaseMind?
    
    CaseMind is an AI-assisted legal research system designed for Pakistani case law. 
    It provides two main features:
    
    **1. Legal Research & Precedent Discovery**
    - Search through Pakistani court cases using natural language
    - Filter by court, year, and matter type
    - Get AI-generated summaries of relevant cases
    
    **2. First-Draft Document Generation**
    - Generate first drafts of legal documents
    - Based entirely on user-provided facts
    - Templates for common document types
    
    ### Technology Stack
    
    - **Backend:** Python with modular architecture
    - **Vector Search:** FAISS for semantic similarity
    - **AI:** OpenAI API for embeddings and generation
    - **Frontend:** Streamlit (demo), designed for migration to React
    
    ### Learning RAG (Retrieval-Augmented Generation)
    
    This system demonstrates key RAG concepts:
    
    1. **Document Processing:** Converting cases to searchable chunks
    2. **Embedding:** Transforming text to vectors
    3. **Vector Search:** Finding similar documents
    4. **Augmented Generation:** Using retrieved content in prompts
    
    ### Disclaimer
    
    This is an academic project and does NOT provide legal advice.
    All outputs are first drafts requiring professional review.
    """)


def main():
    """Main app function."""
    init_session_state()
    render_header()
    
    # Tab navigation
    tab1, tab2, tab3 = st.tabs([
        "🔍 Legal Research", 
        "📝 Document Drafting",
        "ℹ️ About"
    ])
    
    with tab1:
        render_research_tab()
    
    with tab2:
        render_drafting_tab()
    
    with tab3:
        render_about_tab()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <p style="text-align: center; color: #888; font-size: 0.9rem;">
        CaseMind v0.1.0 | Academic Project | FAST University
    </p>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()

