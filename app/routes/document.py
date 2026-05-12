from operator import or_

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Depends,
    Query,
    HTTPException
)

from sqlalchemy.orm import Session

from app.dependencies.database import get_db
from app.dependencies.auth_dependency import get_current_user

from app.models.invoice import Invoice
from app.models.user import User

from app.schema.invoice_schema import (
    InvoiceListResponse,
    InvoiceUploadResponse
)

from app.schema.ask_schema import (
    AskRequest,
    AskResponse
)

from app.utils.meta_schema import InvoiceMeta
from app.utils.utility import parse_invoice_date

from app.services.ocr_service import extract_text_from_file
from app.services.text_filter_service import filter_relevant_lines

from app.services.llm_service import (
    calculate_accuracy_score,
    extract_invoice_llm,
    ask_llm
)

from app.services.chunk_service import chunk_text

from app.services.embedding_service import create_embedding

from app.services.vector_service import (
    store_chunks,
    search_similar_chunks
)

router = APIRouter(
    prefix="/document",
    tags=["Document"]
)


@router.post(
    "/upload-llm",
    response_model=InvoiceUploadResponse
)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    try:

        content = await file.read()

        # OCR
        text = extract_text_from_file(
            file.filename,
            content
        )

        if not text.strip():

            raise HTTPException(
                status_code=400,
                detail="No text extracted from document"
            )

        # Chunking
        chunks = chunk_text(text)

        # Embeddings
        embeddings = [
            create_embedding(chunk)
            for chunk in chunks
        ]

        # Filter relevant text
        filtered_text = filter_relevant_lines(text)

        # LLM Extraction
        structured_data = extract_invoice_llm(
            filtered_text
        )

        # Accuracy
        accuracy_score = calculate_accuracy_score(
            structured_data
        )

        # Save Invoice
        invoice = Invoice(
            invoice_number=structured_data.get(
                "invoice_number"
            ),

            date=parse_invoice_date(
                structured_data.get("date")
            ),

            total_amount=float(
                structured_data.get("total_amount")
            )
            if structured_data.get("total_amount")
            else None,

            vendor_name=structured_data.get(
                "vendor_name"
            ),

            original_filename=file.filename,

            user_id=current_user.id,

            accuracy_score=accuracy_score
        )

        db.add(invoice)

        db.commit()

        db.refresh(invoice)

        # Store Vector Data
        store_chunks(
            chunks=chunks,
            embeddings=embeddings,
            metadata={
                "invoice_id": invoice.id,
                "user_id": current_user.id
            }
        )

        return InvoiceUploadResponse(
            message="Invoice stored successfully",

            invoice_id=invoice.id,

            structured_data=structured_data,

            accuracy_score=accuracy_score
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@router.post(
    "/ask",
    response_model=AskResponse
)
def ask_question(
    request: AskRequest,
    current_user: User = Depends(get_current_user)
):

    try:

        question = request.question

        # Create Query Embedding
        embedding = create_embedding(question)

        # Search Similar Chunks
        results = search_similar_chunks(
    embedding=embedding,
    user_id=current_user.id,
    invoice_id=request.invoice_id
)

        documents = results.get("documents")

        if not documents or not documents[0]:

            raise HTTPException(
                status_code=404,
                detail="No relevant documents found"
            )

        retrieved_chunks = documents[0]

        context = "\n".join(retrieved_chunks)

        prompt = f"""
        Answer ONLY from the context below.

        Context:
        {context}

        Question:
        {question}
        """

        answer = ask_llm(prompt)

        return AskResponse(
            question=question,
            answer=answer,
            chunks_used=retrieved_chunks
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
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
                Invoice.invoice_number.ilike(
                    f"%{search}%"
                ),

                Invoice.vendor_name.ilike(
                    f"%{search}%"
                )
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

    average_accuracy = get_average_accuracy(
        db,
        current_user
    )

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
    db: Session,
    current_user: User
):

    invoices = db.query(Invoice).filter(
        Invoice.user_id == current_user.id
    ).all()

    if not invoices:

        return 0.0

    scores = [
        inv.accuracy_score
        for inv in invoices
        if inv.accuracy_score
    ]

    if not scores:

        return 0.0

    return sum(scores) / len(scores)