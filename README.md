# LuminaLib - Intelligent Library System

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-green.svg)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A production-grade, content-aware library management system with AI-powered book summarization, sentiment analysis, and machine learning-based recommendations.

## 🚀 Quick Start

### One-Command Deployment

```bash
# Clone the repository
git clone <repository-url>
cd luminalib

# Copy environment file
cp .env.example .env

# Start all services
docker-compose up --build
```

**That's it!** The entire stack will be running:
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- MinIO Console: http://localhost:9001
- PostgreSQL: localhost:5432

### First Steps

1. **Create a user account:**
```bash
curl -X POST "http://localhost:8000/auth/signup" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "testuser",
    "password": "securepass123",
    "full_name": "Test User"
  }'
```

2. **Login to get JWT token:**
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "securepass123"
  }'
```

3. **Upload a book (use the token from step 2):**
```bash
curl -X POST "http://localhost:8000/books" \
  -H "Authorization: Bearer <YOUR_TOKEN>" \
  -F "title=Sample Book" \
  -F "author=John Doe" \
  -F "file=@sample.txt"
```

## 📋 Features

### Core Functionality
- ✅ **JWT Authentication** - Secure, stateless authentication
- ✅ **File Upload & Storage** - Real book content ingestion (MinIO/Local)
- ✅ **CRUD Operations** - Complete book management
- ✅ **Borrow/Return System** - Library mechanics with due dates
- ✅ **Review System** - Users review borrowed books (1-5 stars)

### Intelligence Layer
- 🤖 **AI Summarization** - Automatic book summaries using Llama 3
- 📊 **Sentiment Analysis** - Rolling consensus of reader opinions
- 🎯 **ML Recommendations** - Hybrid filtering (content + collaborative)
- 🔄 **Async Processing** - Background tasks with Celery + Redis

### Architecture Highlights
- 🏗️ **Clean Architecture** - Domain-driven design with clear separation
- 🔌 **Dependency Injection** - Swappable implementations via config
- 🐳 **Dockerized** - Complete containerization
- 📝 **Type-Safe** - Full type hints with mypy validation
- ✨ **Code Quality** - Black, isort, pylint configured

## 🏗️ Architecture

```
luminalib/
├── app/
│   ├── domain/              # Business entities & interfaces
│   │   ├── entities/        # User, Book, Review
│   │   └── interfaces/      # Repository, Storage, LLM contracts
│   ├── infrastructure/      # External integrations
│   │   ├── database/        # SQLAlchemy models
│   │   ├── repositories/    # Data access implementations
│   │   ├── storage/         # MinIO & Local storage
│   │   └── llm/             # Ollama & Mock providers
│   ├── application/         # Business logic
│   │   ├── services/        # Auth, Book, Review, Recommendation
│   │   ├── schemas/         # Pydantic models
│   │   └── tasks/           # Celery async tasks
│   ├── api/                 # API layer
│   │   └── v1/endpoints/    # REST endpoints
│   └── core/                # Config, security, DI container
├── docker-compose.yml       # Multi-service orchestration
└── requirements.txt         # Python dependencies
```

For detailed architecture decisions, see [ARCHITECTURE.md](ARCHITECTURE.md).

## 🔧 Configuration

### Swapping Providers

Edit `.env` to change implementations **without code changes**:

```bash
# Switch from MinIO to Local Storage
STORAGE_BACKEND=local  # Options: minio, local

# Switch from Ollama to Mock LLM
LLM_PROVIDER=mock      # Options: ollama, mock
```

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection | `postgresql://...` |
| `REDIS_URL` | Redis for Celery | `redis://localhost:6379/0` |
| `MINIO_ENDPOINT` | MinIO server | `localhost:9000` |
| `OLLAMA_BASE_URL` | Ollama LLM API | `http://localhost:11434` |
| `STORAGE_BACKEND` | Storage implementation | `minio` |
| `LLM_PROVIDER` | LLM implementation | `ollama` |
| `SECRET_KEY` | JWT signing key | *change in production* |

## 📚 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/auth/signup` | POST | Register new user |
| `/auth/login` | POST | Get JWT token |
| `/auth/me` | GET | Get user profile |
| `/books` | POST | Upload book with file |
| `/books` | GET | List books (paginated) |
| `/books/{id}` | GET | Get book details |
| `/books/{id}` | PUT | Update book metadata |
| `/books/{id}` | DELETE | Delete book & file |
| `/books/{id}/borrow` | POST | Borrow book |
| `/books/{id}/return` | POST | Return book |
| `/books/{id}/reviews` | POST | Submit review |
| `/books/{id}/reviews` | GET | Get all reviews |
| `/books/{id}/analysis` | GET | Get AI review analysis |
| `/recommendations` | GET | Get personalized recommendations |

Full API documentation: http://localhost:8000/docs

## 🧪 Development

### Prerequisites
- Docker & Docker Compose
- Python 3.11+ (for local development)
- Git

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run database migrations
alembic upgrade head

# Run locally (requires services)
docker-compose up postgres redis minio ollama
uvicorn app.main:app --reload

# Run Celery worker
celery -A app.application.tasks.celery_app worker --loglevel=info
```

### Code Quality

```bash
# Format code
black app/
isort app/

# Type check
mypy app/

# Lint
pylint app/
```

### Testing

The project includes a comprehensive test suite with **41 tests** covering all major components.

```bash
# Validate test structure (no dependencies required)
python3 validate_tests.py

# Run all tests (in Docker)
docker-compose run --rm api pytest tests/ -v

# Run tests locally
./run_tests.sh

# Run with coverage
pytest tests/ --cov=app --cov-report=html --cov-report=term-missing

# Run specific test category
pytest tests/unit/ -v          # Unit tests only
pytest tests/integration/ -v    # Integration tests only
```

**Test Coverage:**
- ✅ 13 Entity validation tests
- ✅ 10 Repository tests
- ✅ 5 Service layer tests
- ✅ 8 Provider tests (LLM, Storage)
- ✅ 5 API integration tests

See [TEST_VALIDATION_REPORT.md](TEST_VALIDATION_REPORT.md) for detailed test documentation.

### Database Schema

```sql
-- Users
users (id, email, username, hashed_password, full_name, is_active)

-- Books
books (id, title, author, isbn, file_path, summary, review_analysis, available_copies)

-- Borrow Records
borrow_records (id, user_id, book_id, borrowed_at, due_date, returned_at, is_active)

-- Reviews
reviews (id, user_id, book_id, rating, comment, created_at)

-- User Preferences (for ML)
user_preferences (id, user_id, preferred_authors[], preferred_genres[], preferred_tags[])
```

## 🎯 Key Design Decisions

1. **Async-First**: FastAPI + AsyncIO for high concurrency
2. **Background Tasks**: Celery for LLM operations (avoid blocking requests)
3. **Interface Segregation**: All external dependencies behind interfaces
4. **Repository Pattern**: Data access abstraction
5. **JWT Stateless Auth**: Scalable authentication
6. **Content-Aware**: Actual file handling, not just metadata

## 🚨 Production Considerations

- [ ] Change `SECRET_KEY` to strong random value
- [ ] Configure CORS origins properly
- [ ] Enable HTTPS/TLS
- [ ] Add rate limiting
- [ ] Implement proper logging
- [ ] Add monitoring (Prometheus/Grafana)
- [ ] Set up backup strategy for PostgreSQL and MinIO
- [ ] Scale Celery workers based on load

## 📖 Testing

```bash
# Run unit tests
pytest tests/unit -v

# Run integration tests
pytest tests/integration -v

# Coverage report
pytest --cov=app --cov-report=html
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing`)
5. Open Pull Request

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- FastAPI for the amazing framework
- Ollama for local LLM capabilities
- MinIO for S3-compatible storage
- PostgreSQL for reliable data storage

---

**Built with ❤️ for the LuminaLib Technical Challenge**
