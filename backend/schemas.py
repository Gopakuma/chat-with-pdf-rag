from pydantic import BaseModel


class Question(BaseModel):
    question: str


class Source(BaseModel):
    score: float
    text: str


class AnswerResponse(BaseModel):
    answer: str
    sources: list[Source]


class UploadResult(BaseModel):
    filename: str
    chunks: int
