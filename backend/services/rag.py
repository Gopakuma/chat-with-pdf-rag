import math
from backend.config import MIN_SCORE
from backend.services.chunking import chunk_text
from backend.services.gemini import embed, embed_many, generate_the_answer

DOCS = []
doc_vectors = []


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    return dot / (norm_a * norm_b)


def add_document(text):
    chunks = chunk_text(text, size=500, overlap=50)
    vectors = embed_many(chunks)       # risky call first
    DOCS.extend(chunks)
    doc_vectors.extend(vectors)
    return len(chunks)


def search(question, top_k=2):
    q_vec = embed([question])[0]
    scored = [(cosine(q_vec, v), doc) for v, doc in zip(doc_vectors, DOCS)]
    scored.sort(reverse=True)
    return scored[:top_k]


def answer(question):
    if not DOCS:
        return {"answer": "No documents uploaded yet.", "sources": []}

    top = search(question)
    if top[0][0] < MIN_SCORE:
        return {
            "answer": "I'm not sure what you're asking. Could you be more specific?",
            "sources": [],
        }

    context = "\n".join(doc for _, doc in top)
    prompt = (
        "Answer the question using ONLY the context below. "
        "If the answer is not in the context, say you don't know.\n\n"
        f"CONTEXT:\n{context}\n\nQUESTION: {question}"
    )
    text = generate_the_answer(prompt)
    return {
        "answer": text,
        "sources": [{"score": round(s, 3), "text": doc} for s, doc in top],
    }
