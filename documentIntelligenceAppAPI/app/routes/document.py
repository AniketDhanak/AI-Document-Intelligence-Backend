from ast import List
from operator import or_

from app.utils.meta_schema import InvoiceMeta
from app.utils.utility import parse_invoice_date
from fastapi import APIRouter, UploadFile, File, Depends
from app.services.ocr_service import extract_text_from_file
from app.services.llm_service import calculate_accuracy_score, extract_invoice_llm
from app.services.text_filter_service import filter_relevant_lines
from sqlalchemy.orm import Session
from app.dependencies.database import get_db
from app.models.invoice import Invoice
from app.schema.invoice_schema import InvoiceListResponse, InvoiceResponse, InvoiceUploadResponse
from app.services.file_service import save_uploaded_file
from app.dependencies.auth_dependency import get_current_user
from app.models.user import User
from fastapi import Query
from pydantic import ValidationError



router = APIRouter(prefix="/document", tags=["Document"])



@router.post(
    "/upload-llm",
    response_model=InvoiceUploadResponse
)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    content = await file.read()
    
    #save file to disk
    # file_path = save_uploaded_file(
    #     file.filename,
    #     content
    # )

    # OCR
    text = extract_text_from_file(file.filename, content)

    # Filter
    filtered_text = filter_relevant_lines(text)

    # LLM Extraction
    structured_data = extract_invoice_llm(filtered_text)
    
    accuracy_score = calculate_accuracy_score(structured_data)

    # Save to DB
    invoice = Invoice(
        invoice_number=structured_data.get("invoice_number"),
        date=parse_invoice_date(structured_data.get("date")),
        total_amount=float(structured_data.get("total_amount"))
        if structured_data.get("total_amount")
        else None,
        vendor_name=structured_data.get("vendor_name"),
        original_filename=file.filename,
        user_id=current_user.id,
        accuracy_score=accuracy_score
    )

    db.add(invoice)
    db.commit()
    db.refresh(invoice)

    return InvoiceUploadResponse(
    message="Invoice stored successfully",
    invoice_id=invoice.id,
    structured_data=structured_data,
    accuracy_score=accuracy_score,

)

@router.get(
    "/invoices",
    response_model=InvoiceListResponse
)
def get_invoices(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    search: str | None = Query(None),

    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    offset = (page - 1) * limit
    
    

    query = db.query(Invoice).filter(
        Invoice.user_id == current_user.id
    )

    # Search
    if search:
        query = query.filter(
            or_(
                Invoice.invoice_number.ilike(f"%{search}%"),
                Invoice.vendor_name.ilike(f"%{search}%"),
            )
        )

    total = query.count()

    invoices = (
        query
        .order_by(Invoice.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    
    average_accuracy = get_average_accuracy(db, current_user)
    print(f"Average Accuracy Score: {average_accuracy}")

    return InvoiceListResponse(
    data=invoices,
    meta=InvoiceMeta(
        page=page,
        limit=limit,
        total=total,
        pages=(total + limit - 1) // limit,
        search=search,
        average_accuracy=average_accuracy
    )
)
    

def get_average_accuracy(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Invoice).filter(
        Invoice.user_id == current_user.id
    )    
    invoices = query.all()
    if not invoices:
        return 0.0
    total_score = sum(inv.accuracy_score for inv in invoices if inv.accuracy_score)
    return total_score / len(invoices)
