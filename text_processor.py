import openai
import json
import re
from collections import Counter
from typing import Dict, List
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
import os

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('punkt')
    nltk.download('stopwords')

class TextProcessor:
    def __init__(self):
        # Initialize OpenAI client
        self.client = openai.OpenAI(
            api_key=os.getenv("OPENAI_API_KEY", "your-api-key-here")
        )
        self.stop_words = set(stopwords.words('english'))
    
    async def process_text(self, text: str) -> Dict:
        """
        Process text using LLM to generate summary and extract structured data
        """
        try:
            # Generate summary and extract metadata using LLM
            llm_result = await self._call_llm(text)
            
            # Extract keywords using local processing
            keywords = self._extract_keywords(text)
            
            # Calculate confidence score (simple heuristic)
            confidence_score = self._calculate_confidence_score(text, llm_result)
            
            return {
                "summary": llm_result["summary"],
                "title": llm_result["title"],
                "topics": llm_result["topics"],
                "sentiment": llm_result["sentiment"],
                "keywords": keywords,
                "confidence_score": confidence_score
            }
            
        except Exception as e:
            # Handle LLM API failures gracefully
            if "API" in str(e) or "OpenAI" in str(e):
                raise Exception("LLM service temporarily unavailable")
            raise Exception(f"Text processing failed: {str(e)}")
    
    async def _call_llm(self, text: str) -> Dict:
        """
        Call OpenAI API to generate summary and extract metadata
        """
        try:
            prompt = f"""
            Analyze the following text and provide:
            1. A 1-2 sentence summary
            2. A title (if not obvious, create a descriptive one)
            3. 3 key topics
            4. Sentiment (positive/neutral/negative)
            
            Text: {text[:2000]}  # Limit text length for API
            
            Respond in JSON format:
            {{
                "summary": "your summary here",
                "title": "your title here", 
                "topics": ["topic1", "topic2", "topic3"],
                "sentiment": "positive/neutral/negative"
            }}
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a text analysis assistant. Always respond with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.3
            )
            
            result_text = response.choices[0].message.content.strip()
            
            # Clean up the response to ensure it's valid JSON
            if result_text.startswith("```json"):
                result_text = result_text[7:]
            if result_text.endswith("```"):
                result_text = result_text[:-3]
            
            return json.loads(result_text)
            
        except json.JSONDecodeError:
            # Fallback if JSON parsing fails
            return {
                "summary": "Unable to generate summary due to API response format issue",
                "title": "Untitled",
                "topics": ["general"],
                "sentiment": "neutral"
            }
        except Exception as e:
            raise Exception(f"OpenAI API call failed: {str(e)}")
    
    def _extract_keywords(self, text: str) -> List[str]:
        """
        Extract the 3 most frequent nouns from the text
        """
        try:
            # Tokenize and clean text
            tokens = word_tokenize(text.lower())
            
            # Filter out stopwords, punctuation, and short words
            filtered_tokens = [
                token for token in tokens 
                if token.isalpha() 
                and len(token) > 2 
                and token not in self.stop_words
            ]
            
            # Simple noun detection (words that are likely nouns)
            # This is a basic heuristic - in production you'd use proper POS tagging
            noun_candidates = [
                token for token in filtered_tokens 
                if not token.endswith(('ing', 'ed', 'ly', 'er', 'est'))
            ]
            
            # Count frequency and return top 3
            word_counts = Counter(noun_candidates)
            top_keywords = [word for word, count in word_counts.most_common(3)]
            
            return top_keywords if top_keywords else ["text", "content", "information"]
            
        except Exception:
            # Fallback keywords if processing fails
            return ["text", "content", "information"]
    
    def _calculate_confidence_score(self, text: str, llm_result: Dict) -> float:
        """
        Calculate a simple confidence score based on text characteristics
        """
        try:
            # Base confidence
            confidence = 0.8
            
            # Adjust based on text length
            if len(text) < 50:
                confidence -= 0.2
            elif len(text) > 1000:
                confidence += 0.1
            
            # Adjust based on LLM response quality
            if llm_result.get("summary") and len(llm_result["summary"]) > 20:
                confidence += 0.1
            
            # Ensure confidence is between 0 and 1
            return max(0.1, min(1.0, confidence))
            
        except Exception:
            return 0.5  # Default confidence
