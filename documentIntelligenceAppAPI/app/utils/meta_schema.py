from pydantic import BaseModel
from typing import Optional


class PaginationMeta(BaseModel):
    page: int
    limit: int
    total: int
    pages: int
    search: Optional[str] = None
    accuracy_score: Optional[float] = None
    
    
class InvoiceMeta(BaseModel):
    page: int
    limit: int
    total: int
    pages: int
    search: Optional[str] = None
    average_accuracy: Optional[float] = None    