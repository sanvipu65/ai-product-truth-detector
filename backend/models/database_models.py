from sqlalchemy import Column, Integer, String, Float, DateTime, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
import datetime

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    url = Column(String, unique=True, index=True, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    analysis_results = relationship("AnalysisResult", back_populates="product")

class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"))
    
    truth_score = Column(Float)
    fake_review_percentage = Column(Float)
    
    # JSON strings to store arrays/objects
    pros = Column(JSON) # List of strings
    cons = Column(JSON) # List of strings
    sentiment_distribution = Column(JSON) # Dict with real_positive, real_negative, real_neutral counts
    summary = Column(Text)
    recommendation = Column(String) # "Worth buying", "Buy with caution", "Not recommended"
    
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    product = relationship("Product", back_populates="analysis_results")
