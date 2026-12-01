# AI Ethics Compliance Agent
# Built by Trisha J

import streamlit as st
import tempfile
import os
from agent.graph import build_graph
from agent.ingestion import read_document

# Page config
st.set_page_config(
    page_title="AI Ethics Compliance Agent",
    page_icon="⚖️",
    layout="wide"
)

# Title
st.title("⚖️ AI Ethics Compliance Agent")
st.caption("Upload any AI product document and ask compliance questions")

# Suggested questions
SUGGESTED_QUESTIONS = [
    "Is this product compliant with the EU AI Act?",
    "What are the main privacy risks in this document?",
    "Does this system require human oversight?",
    "What bias risks exist in this AI system?",
    "What accountability measures are missing?",
    "Is this considered a high-risk AI system?",
]

# Initialize session state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "document_content" not in st.session_state:
    st.session_state.document_content = ""
if "document_loaded" not in st.session_state:
    st.session_state.document_loaded = False

# Sidebar - document upload
with st.sidebar:
    st.header("📄 Upload Document")
    uploaded_file = st.file_uploader(
        "Upload AI product spec or policy doc",
        type=["pdf", "txt"]
    )
    
    if uploaded_file:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=f".{uploaded_file.name.split('.')[-1]}"
        ) as tmp:
            tmp.write(uploaded_file.read())
            tmp_path = tmp.name
        
        content = read_document(tmp_path)
        st.session_state.document_content = content
        st.session_state.document_loaded = True
        os.unlink(tmp_path)
        
        st.success(f"✅ Loaded: {uploaded_file.name}")
        st.caption(f"{len(content)} characters loaded")
    
    st.divider()
    
    if st.button("🗑️ Clear conversation"):
        st.session_state.chat_history = []
        st.rerun()

    st.divider()
    st.caption("Built by Trisha J")

# Main area
if not st.session_state.document_loaded:
    st.info("👈 Upload a document to get started")
    
    st.subheader("💡 What can I help you with?")
    for q in SUGGESTED_QUESTIONS:
        st.write(f"• {q}")

else:
    # Show suggested questions if no chat yet
    if not st.session_state.chat_history:
        st.subheader("💡 Suggested questions - click to ask:")
        
        cols = st.columns(2)
        for i, question in enumerate(SUGGESTED_QUESTIONS):
            with cols[i % 2]:
                if st.button(question, key=f"suggest_{i}"):
                    st.session_state.pending_question = question
                    st.rerun()

    # Display chat history
    for message in st.session_state.chat_history:
        if message.startswith("You:"):
            st.chat_message("user").write(message[4:].strip())
        else:
            st.chat_message("assistant").write(message[8:].strip())

    # Handle pending question from suggested buttons
    if "pending_question" in st.session_state:
        question = st.session_state.pending_question
        del st.session_state.pending_question
        
        with st.chat_message("user"):
            st.write(question)
        
        with st.chat_message("assistant"):
            with st.spinner("🤔 Analyzing..."):
                graph = build_graph()
                
                result = graph.invoke({
                    "question": question,
                    "document_content": st.session_state.document_content,
                    "retrieved_frameworks": [],
                    "retrieved_chunks": [],
                    "review_findings": "",
                    "quality_score": 0,
                    "retry_count": 0,
                    "human_approved": False,
                    "final_answer": "",
                    "chat_history": st.session_state.chat_history
                })
                
                answer = result["final_answer"]
                st.write(answer)
        
        st.session_state.chat_history.append(f"You: {question}")
        st.session_state.chat_history.append(f"Agent: {answer}")
        st.rerun()

    # Chat input
    question = st.chat_input("Ask a compliance question about your document...")
    
    if question:
        with st.chat_message("user"):
            st.write(question)
        
        with st.chat_message("assistant"):
            with st.spinner("🤔 Analyzing..."):
                graph = build_graph()
                
                result = graph.invoke({
                    "question": question,
                    "document_content": st.session_state.document_content,
                    "retrieved_frameworks": [],
                    "retrieved_chunks": [],
                    "review_findings": "",
                    "quality_score": 0,
                    "retry_count": 0,
                    "human_approved": False,
                    "final_answer": "",
                    "chat_history": st.session_state.chat_history
                })
                
                answer = result["final_answer"]
                st.write(answer)
        
        st.session_state.chat_history.append(f"You: {question}")
        st.session_state.chat_history.append(f"Agent: {answer}")
        st.rerun()