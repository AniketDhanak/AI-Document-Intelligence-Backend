from sqlalchemy import Column, Integer, String, Float
from app.database import Base
from sqlalchemy import ForeignKey
from sqlalchemy import Date


class Invoice(Base):

    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    invoice_number = Column(String(255), nullable=True)
    date = Column(Date, nullable=True)
    total_amount = Column(Float, nullable=True)
    vendor_name = Column(String(255), nullable=True)
    accuracy_score = Column(Float, nullable=True)
    original_filename = Column(String(255), nullable=True)
    file_path = Column(String(500), nullable=True)