# Text Analysis API

A FastAPI-based service that processes unstructured text using LLM to generate summaries and extract structured metadata.

## Features

- **Text Processing**: Uses OpenAI GPT-3.5-turbo to generate 1-2 sentence summaries and extract metadata
- **Structured Data Extraction**: Extracts title, topics, sentiment, and keywords
- **Keyword Extraction**: Implements local noun frequency analysis (not LLM-based)
- **Database Persistence**: SQLite database for storing analysis results
- **Search Functionality**: Search analyses by topic or keyword
- **Error Handling**: Graceful handling of empty input and LLM API failures
- **Confidence Scoring**: Simple heuristic-based confidence scoring

## Setup Instructions

### Prerequisites

- Python 3.8+
- OpenAI API key

### Installation

1. **Clone and navigate to the project directory**
   ```bash
   cd "D:\Skill_test\Software Engineer- Jouster"
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   # Create a .env file or set environment variable
   export OPENAI_API_KEY="your-openai-api-key-here"
   ```

4. **Run the application**
   ```bash
   python main.py
   ```

The API will be available at `http://localhost:8000`

### API Documentation

Once running, visit `http://localhost:8000/docs` for interactive API documentation.

## API Endpoints

### POST /analyze
Analyze text and return summary with structured metadata.

**Request Body:**
```json
{
  "text": "Your text to analyze here..."
}
```

**Response:**
```json
{
  "id": 1,
  "summary": "Generated summary",
  "title": "Extracted title",
  "topics": ["topic1", "topic2", "topic3"],
  "sentiment": "positive",
  "keywords": ["keyword1", "keyword2", "keyword3"],
  "confidence_score": 0.85
}
```

### GET /search
Search stored analyses by topic or keyword.

**Query Parameters:**
- `topic` (optional): Search by topic
- `keyword` (optional): Search by keyword

**Example:** `GET /search?topic=technology&keyword=ai`

### GET /health
Health check endpoint.

## Design Choices & Architecture

### Why This Structure?

**1. FastAPI Framework**
- Chosen for its automatic OpenAPI documentation, built-in validation, and excellent async support
- Provides type safety with Pydantic models and clear error handling
- Minimal boilerplate compared to Flask, making it ideal for rapid prototyping

**2. Modular Architecture**
- Separated concerns into distinct modules: `text_processor.py` (LLM integration), `database_operations.py` (data persistence), `models.py` (data structures)
- This separation allows for easy testing, maintenance, and potential future extensions
- Each module has a single responsibility, following clean architecture principles

**3. SQLite Database**
- Lightweight and requires no external setup, perfect for a prototype
- SQLAlchemy ORM provides database abstraction and easy schema management
- JSON fields for topics/keywords allow flexible querying while maintaining structure

**4. Local Keyword Extraction**
- Implemented custom noun frequency analysis instead of relying on LLM for keywords
- This reduces API costs, improves performance, and demonstrates local processing capabilities
- Uses NLTK for tokenization and stopword filtering with simple heuristics for noun detection

**5. Error Handling Strategy**
- Graceful degradation: API failures return meaningful error messages instead of crashing
- Input validation prevents empty text processing
- Confidence scoring provides transparency about result quality

### Trade-offs Made Due to Time Constraints

**1. Simplified Keyword Extraction**
- Used basic heuristics instead of proper POS tagging for noun detection
- In production, would implement more sophisticated NLP techniques

**2. Basic Confidence Scoring**
- Simple heuristic based on text length and LLM response quality
- Could be enhanced with more sophisticated metrics

**3. Limited Testing**
- Focused on core functionality over comprehensive test coverage
- Would add unit tests for each module in production

**4. Single Database Connection**
- Used a single database session for simplicity
- Production would implement proper connection pooling

**5. No Authentication/Authorization**
- Prototype focuses on core functionality
- Production would require proper security measures

## Example Usage

```bash
# Analyze text
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{"text": "Artificial intelligence is transforming healthcare by enabling faster diagnosis and personalized treatment plans."}'

# Search by topic
curl "http://localhost:8000/search?topic=healthcare"

# Search by keyword  
curl "http://localhost:8000/search?keyword=artificial"
```

## Database Schema

The `analyses` table stores:
- `id`: Primary key
- `text`: Original input text
- `summary`: LLM-generated summary
- `title`: Extracted or generated title
- `topics`: JSON array of key topics
- `sentiment`: positive/neutral/negative
- `keywords`: JSON array of extracted keywords
- `confidence_score`: Calculated confidence (0-1)
- `created_at`: Timestamp

## Future Enhancements

- Batch processing for multiple texts
- Docker containerization
- Comprehensive test suite
- Enhanced confidence scoring
- Caching for repeated analyses
- Rate limiting and authentication
