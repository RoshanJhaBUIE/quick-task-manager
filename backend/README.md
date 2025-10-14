# FastAPI Text Analysis Backend

A production-ready FastAPI backend for comprehensive text analysis including word count, character count, sentence count, reading time estimation, and sentiment analysis.

## Features

- **Text Analysis**: Word count, character count, sentence count
- **Reading Time**: Estimated reading time based on 200 words per minute
- **Sentiment Analysis**: Keyword-based sentiment classification (positive, neutral, negative)
- **CORS Support**: Cross-origin resource sharing enabled
- **Error Handling**: Comprehensive error handling with proper HTTP status codes
- **API Documentation**: Auto-generated OpenAPI/Swagger documentation
- **Production Ready**: Structured logging, validation, and error responses

## API Endpoints

### Health Check
- **GET** `/` - Returns service status
- Response: `{"status": "Backend is running"}`

### Text Analysis
- **POST** `/api/analyze` - Analyzes text and returns comprehensive statistics
- Request Body:
  ```json
  {
    "text": "Your text to analyze here"
  }
  ```
- Response:
  ```json
  {
    "word_count": 10,
    "char_count": 50,
    "sentence_count": 2,
    "reading_time": 0.05,
    "sentiment": "positive"
  }
  ```

## Installation

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

### Development Mode
```bash
python main.py
```

### Production Mode
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Testing the API

### Using curl
```bash
# Health check
curl http://localhost:8000/

# Text analysis
curl -X POST "http://localhost:8000/api/analyze" \
     -H "Content-Type: application/json" \
     -d '{"text": "This is a great example of text analysis!"}'
```

### Using Python requests
```python
import requests

# Health check
response = requests.get("http://localhost:8000/")
print(response.json())

# Text analysis
data = {"text": "This is a great example of text analysis!"}
response = requests.post("http://localhost:8000/api/analyze", json=data)
print(response.json())
```

## Error Handling

The API includes comprehensive error handling:

- **400 Bad Request**: Invalid input data
- **422 Unprocessable Entity**: Validation errors
- **500 Internal Server Error**: Server-side errors
- **404 Not Found**: Endpoint not found

## Sentiment Analysis

The sentiment analysis uses a keyword-based approach:

- **Positive keywords**: good, great, excellent, amazing, wonderful, etc.
- **Negative keywords**: bad, terrible, awful, horrible, disappointing, etc.
- **Neutral**: Default when no strong positive or negative keywords are found

## Production Deployment

For production deployment, consider:

1. Setting up proper logging
2. Using environment variables for configuration
3. Implementing rate limiting
4. Adding authentication if needed
5. Using a production ASGI server like Gunicorn
6. Setting up monitoring and health checks

## Environment Variables

Create a `.env` file for configuration:

```env
# Server configuration
HOST=0.0.0.0
PORT=8000
DEBUG=False

# CORS configuration
ALLOWED_ORIGINS=http://localhost:3000,https://yourdomain.com

# Reading speed configuration
WORDS_PER_MINUTE=200
```
