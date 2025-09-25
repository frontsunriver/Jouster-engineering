from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class AnalysisRequest(BaseModel):
    text: str

class AnalysisResponse(BaseModel):
    id: int
    summary: str
    title: str
    topics: List[str]
    sentiment: str
    keywords: List[str]
    confidence_score: float

class SearchRequest(BaseModel):
    topic: Optional[str] = None
    keyword: Optional[str] = None

class AnalysisRecord(BaseModel):
    id: int
    text: str
    summary: str
    title: str
    topics: List[str]
    sentiment: str
    keywords: List[str]
    confidence_score: float
    created_at: datetime
