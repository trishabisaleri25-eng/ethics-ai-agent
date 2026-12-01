# AI Ethics Compliance Agent
# Built by Trisha J

from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter

def read_document(file_path: str) -> str:
    """
    Reads a PDF or text file and returns its content as a string.
    """
    if file_path.endswith(".pdf"):
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text
    elif file_path.endswith(".txt"):
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    else:
        raise ValueError("Only PDF and TXT files are supported")


def chunk_document(text: str) -> list:
    """
    Splits document into chunks for retrieval.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    return splitter.split_text(text)


def retrieve_relevant_chunks(question: str, chunks: list, top_k: int = 3) -> list:
    """
    Simple keyword-based retrieval from chunks.
    Returns most relevant chunks for the question.
    """
    question_words = set(question.lower().split())
    
    scored_chunks = []
    for chunk in chunks:
        chunk_words = set(chunk.lower().split())
        overlap = len(question_words & chunk_words)
        scored_chunks.append((overlap, chunk))
    
    scored_chunks.sort(reverse=True)
    return [chunk for _, chunk in scored_chunks[:top_k]]