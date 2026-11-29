from fastapi import APIRouter
from backend.schemas import Question, AnswerResponse
from backend.services.rag import answer

router = APIRouter(prefix="/rag", tags=["rag"])


@router.post("/ask", response_model=AnswerResponse)
def ask(body: Question):
    return answer(body.question)
