from fastapi import APIRouter, HTTPException, Depends
from models.schemas import AnalysisRequest, AnalysisResponse
from services.scraper import scraper
from services.nlp_model import nlp_processor

router = APIRouter()

@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_product(request: AnalysisRequest):
    if not request.url and not request.text:
        raise HTTPException(status_code=400, detail="Must provide either URL or manual text")
        
    product_name = "Unknown Product"
    reviews = []
    
    # 1. Extraction Phase
    if request.url:
        if "flipkart.com" in request.url.lower():
            result = scraper.scrape_flipkart(request.url)
        else:
            result = scraper.scrape_amazon(request.url)
            
        if result["status"] == "error":
            raise HTTPException(status_code=400, detail=result.get("message", "Failed to scrape URL"))
        product_name = result["product_name"]
        reviews = result["reviews"]
        
    elif request.text:
        result = scraper.process_manual_input(request.text)
        product_name = result["product_name"]
        reviews = result["reviews"]
        
    if not reviews:
         raise HTTPException(status_code=400, detail="No reviews found for analysis")
         
    # 2. NLP Processing Phase
    try:
        analysis = nlp_processor.analyze_reviews(reviews)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing reviews: {str(e)}")
        
    # 3. Format Response
    return AnalysisResponse(
        product_name=product_name,
        truth_score=analysis["truth_score"],
        average_rating=analysis.get("average_rating", 0.0),
        fake_review_percentage=analysis["fake_review_percentage"],
        sentiment_distribution=analysis["sentiment_distribution"],
        summary=analysis["summary"],
        pros=analysis["pros"],
        cons=analysis["cons"],
        recommendation=analysis["recommendation"]
    )