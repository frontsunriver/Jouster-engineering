from sqlalchemy.orm import Session
from database import SessionLocal, Analysis
from typing import List, Optional, Dict
import json

class DatabaseOperations:
    def __init__(self):
        self.db = SessionLocal()
    
    def store_analysis(self, text: str, summary: str, title: str, 
                      topics: List[str], sentiment: str, keywords: List[str], 
                      confidence_score: float) -> int:
        """
        Store analysis results in the database
        """
        try:
            analysis = Analysis(
                text=text,
                summary=summary,
                title=title,
                topics=json.dumps(topics),
                sentiment=sentiment,
                keywords=json.dumps(keywords),
                confidence_score=confidence_score
            )
            
            self.db.add(analysis)
            self.db.commit()
            self.db.refresh(analysis)
            
            return analysis.id
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Failed to store analysis: {str(e)}")
    
    def search_analyses(self, topic: Optional[str] = None, keyword: Optional[str] = None) -> List[Dict]:
        """
        Search analyses by topic or keyword
        """
        try:
            query = self.db.query(Analysis)
            
            if topic:
                # Search in topics field
                query = query.filter(Analysis.topics.contains(f'"{topic}"'))
            
            if keyword:
                # Search in keywords field
                query = query.filter(Analysis.keywords.contains(f'"{keyword}"'))
            
            results = query.order_by(Analysis.created_at.desc()).all()
            
            return [
                {
                    "id": result.id,
                    "summary": result.summary,
                    "title": result.title,
                    "topics": json.loads(result.topics),
                    "sentiment": result.sentiment,
                    "keywords": json.loads(result.keywords),
                    "confidence_score": result.confidence_score,
                    "created_at": result.created_at.isoformat()
                }
                for result in results
            ]
            
        except Exception as e:
            raise Exception(f"Search failed: {str(e)}")
    
    def get_analysis_by_id(self, analysis_id: int) -> Optional[Dict]:
        """
        Get a specific analysis by ID
        """
        try:
            result = self.db.query(Analysis).filter(Analysis.id == analysis_id).first()
            
            if not result:
                return None
            
            return {
                "id": result.id,
                "text": result.text,
                "summary": result.summary,
                "title": result.title,
                "topics": json.loads(result.topics),
                "sentiment": result.sentiment,
                "keywords": json.loads(result.keywords),
                "confidence_score": result.confidence_score,
                "created_at": result.created_at.isoformat()
            }
            
        except Exception as e:
            raise Exception(f"Failed to get analysis: {str(e)}")
    
    def close(self):
        """
        Close database connection
        """
        self.db.close()
