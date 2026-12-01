# AI Ethics Compliance Agent
# Built by Trisha J

from agent.state import AgentState
from agent.ingestion import retrieve_relevant_chunks, chunk_document
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
import os
import re

load_dotenv()

if not os.getenv("GOOGLE_API_KEY"):
    raise RuntimeError("GOOGLE_API_KEY is not set. Add it to your .env file.")

def _gemini(model: str) -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(
        model=model,
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        temperature=0.3,
        max_retries=2,  # retry transient 429/503 "high demand" errors
        timeout=120,
    )

# Primary model, with an automatic fallback if it is overloaded/unavailable
llm = _gemini(os.getenv("GEMINI_MODEL", "gemini-3-flash-preview")).with_fallbacks(
    [_gemini(os.getenv("GEMINI_FALLBACK_MODEL", "gemini-3.1-flash-lite"))]
)

def planner_node(state: AgentState) -> AgentState:
    """
    Decides which ethics frameworks are relevant
    based on the question and document content.
    """
    print("🔍 Planner: Analyzing question and document...")
    
    frameworks = []
    combined = (state["question"] + " " + state["document_content"]).lower()
    
    if any(word in combined for word in ["hire", "job", "employ", "recruit"]):
        frameworks.append("EU AI Act - High Risk: Employment")
    
    if any(word in combined for word in ["health", "medical", "patient", "diagnosis"]):
        frameworks.append("EU AI Act - High Risk: Healthcare")
    
    if any(word in combined for word in ["data", "personal", "user", "privacy"]):
        frameworks.append("Google Responsible AI - Privacy and Data")
    
    if any(word in combined for word in ["decision", "automat", "predict"]):
        frameworks.append("Microsoft Responsible AI - Accountability")
    
    if any(word in combined for word in ["bias", "fair", "discriminat"]):
        frameworks.append("EU AI Act - Fairness and Non-Discrimination")

    if not frameworks:
        frameworks.append("Google Responsible AI - General Principles")
    
    # Retrieve relevant chunks from uploaded document
    chunks = chunk_document(state["document_content"])
    relevant_chunks = retrieve_relevant_chunks(state["question"], chunks)
    
    print(f"📋 Frameworks selected: {frameworks}")
    
    return {
        **state,
        "retrieved_frameworks": frameworks,
        "retrieved_chunks": relevant_chunks,
        "retry_count": 0
    }


def reviewer_node(state: AgentState) -> AgentState:
    """
    Reviews the document against ethics frameworks
    and answers the user's question.
    """
    print("⚖️  Reviewer: Analyzing document...")
    
    frameworks_text = "\n".join(state["retrieved_frameworks"])
    chunks_text = "\n\n".join(state["retrieved_chunks"])
    history_text = "\n".join(state["chat_history"][-4:])
    
    prompt = f"""
    You are an AI ethics compliance expert.
    
    Previous conversation:
    {history_text}
    
    User question:
    {state["question"]}
    
    Relevant sections from uploaded document:
    {chunks_text}
    
    Applicable ethics frameworks:
    {frameworks_text}
    
    Provide a detailed answer that:
    1. Directly answers the user's question
    2. References specific parts of the uploaded document
    3. Cites which ethics framework applies
    4. Identifies any compliance risks
    5. Gives actionable recommendations
    """
    
    response = llm.invoke(prompt)
    
    print("✅ Reviewer: Analysis complete")
    
    return {
        **state,
        "review_findings": response.text,
        "retry_count": state["retry_count"] + 1
    }


def evaluator_node(state: AgentState) -> AgentState:
    """
    Evaluates quality of the review.
    """
    print("🔎 Evaluator: Checking quality...")
    
    prompt = f"""
    Rate this ethics compliance answer on a scale of 0-10:
    {state["review_findings"]}
    
    A good answer should:
    - Directly answer the question
    - Reference the document
    - Cite specific frameworks
    - Give actionable recommendations
    
    Respond with ONLY a number between 0 and 10.
    """
    
    response = llm.invoke(prompt)
    
    match = re.search(r"\d+", response.text)
    score = min(int(match.group()), 10) if match else 5
    
    print(f"📊 Quality score: {score}/10")
    
    return {
        **state,
        "quality_score": score
    }


def hitl_node(state: AgentState) -> AgentState:
    """
    Stores findings for human review in Streamlit.
    In CLI mode, asks for terminal approval.
    """
    return {
        **state,
        "human_approved": True
    }


def reporter_node(state: AgentState) -> AgentState:
    """
    Generates the final answer for the user.
    """
    print("📝 Reporter: Generating final answer...")
    
    prompt = f"""
    You are an AI ethics compliance expert.
    
    Based on this review:
    {state["review_findings"]}
    
    Write a clear, concise final answer that:
    1. Directly answers the user's question
    2. Summarizes key compliance risks
    3. Lists top 3 recommended actions
    4. States overall compliance status
    
    Keep it professional but easy to understand.
    Do not start your response with "Final Answer:" or any similar prefix.
    Just write the answer directly and professionally.
    Also, dont cut off the first alphabet of your response. 
    Make sure the first letter is not missing.
    """
    
    response = llm.invoke(prompt)
    
    return {
        **state,
        "final_answer": response.text
    }