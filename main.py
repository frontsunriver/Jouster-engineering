from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
from database import get_db, init_db
from models import AnalysisRequest, AnalysisResponse, SearchRequest
from text_processor import TextProcessor
from database_operations import DatabaseOperations

app = FastAPI(title="Text Analysis API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database
init_db()

# Initialize text processor and database operations
text_processor = TextProcessor()
db_ops = DatabaseOperations()

@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_text(request: AnalysisRequest):
    """
    Analyze text and return summary with structured metadata
    """
    try:
        # Validate input
        if not request.text or not request.text.strip():
            raise HTTPException(status_code=400, detail="Text input cannot be empty")
        
        # Process text with LLM
        analysis_result = await text_processor.process_text(request.text)
        
        # Store in database
        analysis_id = db_ops.store_analysis(
            text=request.text,
            summary=analysis_result["summary"],
            title=analysis_result["title"],
            topics=analysis_result["topics"],
            sentiment=analysis_result["sentiment"],
            keywords=analysis_result["keywords"],
            confidence_score=analysis_result.get("confidence_score", 0.8)
        )
        
        return AnalysisResponse(
            id=analysis_id,
            summary=analysis_result["summary"],
            title=analysis_result["title"],
            topics=analysis_result["topics"],
            sentiment=analysis_result["sentiment"],
            keywords=analysis_result["keywords"],
            confidence_score=analysis_result.get("confidence_score", 0.8)
        )
        
    except Exception as e:
        if "API" in str(e) or "OpenAI" in str(e):
            raise HTTPException(status_code=503, detail="LLM service temporarily unavailable")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@app.get("/search")
async def search_analyses(topic: Optional[str] = None, keyword: Optional[str] = None):
    """
    Search stored analyses by topic or keyword
    """
    try:
        results = db_ops.search_analyses(topic=topic, keyword=keyword)
        return {"results": results, "count": len(results)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@app.get("/health")
async def health_check():
    """
    Health check endpoint
    """
    return {"status": "healthy", "service": "text-analysis-api"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
