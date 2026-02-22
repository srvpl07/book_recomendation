# LuminaLib Startup Guide

## Quick Start Commands

### 1. Initialize Environment
```bash
# Copy environment template
cp .env.example .env

# Optional: Modify .env for your preferences
# nano .env
```

### 2. Start All Services
```bash
# Build and start everything
docker-compose up --build

# Or run in detached mode
docker-compose up --build -d
```

### 3. Verify Services
```bash
# Check all containers are running
docker-compose ps

# View logs
docker-compose logs -f api
docker-compose logs -f celery_worker
```

### 4. Initialize Ollama Model (First Time Only)
```bash
# Wait for Ollama container to be healthy (~60 seconds)
# Then check if llama3 is pulled
docker exec luminalib_ollama ollama list

# If not listed, pull manually
docker exec luminalib_ollama ollama pull llama3
```

### 5. Test API
```bash
# Health check
curl http://localhost:8000/health

# API documentation
open http://localhost:8000/docs
```

## Testing the Complete Flow

### Step 1: Create User
```bash
curl -X POST "http://localhost:8000/auth/signup" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "alice@example.com",
    "username": "alice",
    "password": "securepass123",
    "full_name": "Alice Johnson"
  }'
```

### Step 2: Login
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "alice",
    "password": "securepass123"
  }'
```

Save the `access_token` from response!

### Step 3: Upload a Book
```bash
# Replace YOUR_TOKEN with the token from step 2
curl -X POST "http://localhost:8000/books" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "title=The Journey Begins" \
  -F "author=Sample Author" \
  -F "description=An epic adventure story" \
  -F "file=@sample_book.txt"
```

### Step 4: Check Book (Wait ~30 seconds for summary)
```bash
curl -X GET "http://localhost:8000/books/1" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Step 5: Borrow the Book
```bash
curl -X POST "http://localhost:8000/books/1/borrow" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Step 6: Submit a Review
```bash
curl -X POST "http://localhost:8000/books/1/reviews" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "rating": 5,
    "comment": "Amazing book! Very engaging story."
  }'
```

### Step 7: Get Recommendations
```bash
curl -X GET "http://localhost:8000/recommendations?limit=5" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Step 8: View Review Analysis
```bash
curl -X GET "http://localhost:8000/books/1/analysis" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Troubleshooting

### Ollama Model Not Loading
```bash
# Check Ollama logs
docker-compose logs ollama

# Manually pull model
docker exec -it luminalib_ollama ollama pull llama3
```

### MinIO Access Issues
```bash
# Access MinIO console
open http://localhost:9001

# Login: minioadmin / minioadmin
# Check if luminalib-books bucket exists
```

### Database Connection Issues
```bash
# Check PostgreSQL logs
docker-compose logs postgres

# Access database directly
docker exec -it luminalib_postgres psql -U lumina -d luminalib
```

### Celery Tasks Not Running
```bash
# Check Celery worker logs
docker-compose logs celery_worker

# Check Redis connection
docker exec -it luminalib_redis redis-cli ping
```

## Development Mode

### Run with Hot Reload
```bash
# API auto-reloads on code changes (already configured in docker-compose)
docker-compose up api

# View real-time logs
docker-compose logs -f api celery_worker
```

### Run Tests
```bash
# Inside the container
docker exec -it luminalib_api pytest tests/ -v

# With coverage
docker exec -it luminalib_api pytest --cov=app tests/
```

### Code Quality Checks
```bash
# Format code
docker exec -it luminalib_api black app/

# Sort imports
docker exec -it luminalib_api isort app/

# Type checking
docker exec -it luminalib_api mypy app/

# Linting
docker exec -it luminalib_api pylint app/
```

## Swapping Providers

### Use Mock LLM Instead of Ollama
```bash
# Edit .env
LLM_PROVIDER=mock

# Restart services
docker-compose restart api celery_worker
```

### Use Local Storage Instead of MinIO
```bash
# Edit .env
STORAGE_BACKEND=local

# Restart API
docker-compose restart api
```

## Stopping Services

```bash
# Stop all but keep data
docker-compose stop

# Stop and remove containers (data persists in volumes)
docker-compose down

# Remove everything including volumes (CAUTION: data loss)
docker-compose down -v
```

## Production Deployment Notes

1. **Change SECRET_KEY**: Generate strong random key
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

2. **Configure CORS**: Update allowed origins in `app/main.py`

3. **Enable HTTPS**: Use reverse proxy (Nginx) with SSL certificates

4. **Scale Workers**: 
   ```bash
   docker-compose up --scale celery_worker=3
   ```

5. **Monitor**: Add logging aggregation (ELK stack, Datadog, etc.)

---

**You're all set! 🚀 Start building with LuminaLib!**
