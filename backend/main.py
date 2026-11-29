from fastapi import FastAPI
from backend.routes import ask, documents

app = FastAPI(title="Chat with PDF RAG")
app.include_router(ask.router)
app.include_router(documents.router)
