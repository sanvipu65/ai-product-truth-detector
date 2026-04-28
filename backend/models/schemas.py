from pydantic import BaseModel, Field
from typing import List, Dict, Optional
import datetime

class AnalysisRequest(BaseModel):
    url: Optional[str] = None
    text: Optional[str] = None

class AnalysisResponse(BaseModel):
    product_name: str
    truth_score: float = Field(..., ge=1, le=10, description="Score from 1 to 10")
    average_rating: float = Field(..., ge=0, le=5)
    fake_review_percentage: float = Field(..., ge=0, le=100)
    pros: List[str]
    cons: List[str]
    sentiment_distribution: Dict[str, int]
    summary: str
    recommendation: str

class ProductResponse(BaseModel):
    id: int
    name: str
    url: Optional[str]
    created_at: datetime.datetime
    
    class Config:
        from_attributes = True

class HealthResponse(BaseModel):
    status: str
    message: str