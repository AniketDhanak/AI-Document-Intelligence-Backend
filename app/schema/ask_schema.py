from pydantic import BaseModel


class AskRequest(BaseModel):
    invoice_id: int
    question: str


class AskResponse(BaseModel):

    question: str
    answer: str
    chunks_used: list[str]