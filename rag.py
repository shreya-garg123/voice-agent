import math
from pathlib import Path
from typing import Optional

from langchain_google_genai import GoogleGenerativeAIEmbeddings
from pydantic import BaseModel

from detail_llm import llm

class Answer(BaseModel):
    found: bool
    answer: Optional[str] = None

embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
chunks = [c.strip() for c in Path("faq.md").read_text(encoding="utf-8").split("## ") if c.strip()]
vectors = embeddings.embed_documents(chunks)

def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.hypot(*a) * math.hypot(*b))

def answer_question(question):
    """Returns an answer from the FAQ, or None."""
    q = embeddings.embed_query(question)
    ranked = sorted(zip(chunks, vectors), key=lambda p: cosine(q, p[1]), reverse=True)
    context = "\n\n".join(chunk for chunk, _ in ranked[:3])
    result = llm.with_structured_output(Answer).invoke(
        "Answer only from the context. If it does not directly answer the question, "
        "set found=false. A visit or service charge is NOT the total repair cost. "
        "Reply in the customer's language.\n"
        f"Context:\n{context}\n\nQuestion: {question}")
    return result.answer if result.found else None