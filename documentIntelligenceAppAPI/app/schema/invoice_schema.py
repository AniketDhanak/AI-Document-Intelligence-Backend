from sqlite3 import Date

from app.utils.meta_schema import InvoiceMeta, PaginationMeta
from pydantic import BaseModel, Field
from typing import Optional


class InvoiceExtractedData(BaseModel):

    invoice_number: Optional[str] = Field(
        default=None,
        example="INV-1001"
    )

    date: Optional[str] = Field(
        default=None,
        example="2026-05-07"
    )

    total_amount: Optional[float] = Field(
        default=None,
        example=1125.76
    )

    vendor_name: Optional[str] = Field(
        default=None,
        example="Airtel"
    )


class InvoiceUploadResponse(BaseModel):

    message: str = Field(
        example="Invoice stored successfully"
    )

    invoice_id: int = Field(
        example=1
    )

    structured_data: InvoiceExtractedData
    accuracy_score: float
    
    
    
class InvoiceResponse(BaseModel):

    id: int
    invoice_number: Optional[str]
    date: Optional[Date]
    total_amount: Optional[float]
    vendor_name: Optional[str]
    original_filename: Optional[str]
    accuracy_score: Optional[float]

    class Config:
        from_attributes = True    

class InvoiceListResponse(BaseModel):
    data: list[InvoiceResponse]
    meta: InvoiceMeta        