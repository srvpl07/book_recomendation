# LuminaLib Architecture Documentation

## Overview

LuminaLib implements **Clean Architecture** principles with strict separation of concerns across four main layers:

1. **Domain Layer** - Business entities and core interfaces
2. **Application Layer** - Business logic and use cases
3. **Infrastructure Layer** - External integrations and implementations
4. **API Layer** - HTTP endpoints and request/response handling

## Design Principles

### SOLID Principles

#### Single Responsibility Principle (SRP)
Each class has one reason to change:
- `AuthService` - Only handles authentication logic
- `BookService` - Only manages book operations
- `SQLAlchemyBookRepository` - Only handles book data access

#### Open/Closed Principle (OCP)
System is open for extension, closed for modification:
- New storage providers can be added without changing existing code
- New LLM providers can be plugged in via interface

#### Liskov Substitution Principle (LSP)
Implementations can be swapped without breaking the system:
```python
# Can swap between MinIO and Local storage seamlessly
storage: StorageProvider = MinIOStorageProvider()
storage: StorageProvider = LocalStorageProvider()
```

#### Interface Segregation Principle (ISP)
Clients depend only on interfaces they use:
- `StorageProvider` - Only file operations
- `LLMProvider` - Only AI operations
- `BookRepository` - Only book data access

#### Dependency Inversion Principle (DIP)
High-level modules depend on abstractions:
```python
class BookService:
    def __init__(
        self,
        book_repo: BookRepository,  # Interface, not concrete
        storage: StorageProvider,    # Interface, not concrete
        llm: LLMProvider,            # Interface, not concrete
    ):
        ...
```

## Layer Architecture

```
┌─────────────────────────────────────────────┐
│           API Layer (FastAPI)               │
│  ┌────────────────────────────────────┐    │
│  │ Endpoints: auth, books, reviews    │    │
│  └────────────────────────────────────┘    │
└──────────────────┬──────────────────────────┘
                   │ HTTP Requests
┌──────────────────▼──────────────────────────┐
│        Application Layer (Services)         │
│  ┌────────────────────────────────────┐    │
│  │ AuthService, BookService,          │    │
│  │ ReviewService, RecommendationService│   │
│  └────────────────────────────────────┘    │
└──────────────────┬──────────────────────────┘
                   │ Uses Interfaces
┌──────────────────▼──────────────────────────┐
│         Domain Layer (Entities)             │
│  ┌────────────────────────────────────┐    │
│  │ User, Book, Review                 │    │
│  │ Interfaces: Repository, Storage, LLM│   │
│  └────────────────────────────────────┘    │
└──────────────────┬──────────────────────────┘
                   │ Implemented by
┌──────────────────▼──────────────────────────┐
│    Infrastructure Layer (Implementations)   │
│  ┌────────────────────────────────────┐    │
│  │ Repositories, MinIO, Ollama        │    │
│  │ Database Models                    │    │
│  └────────────────────────────────────┘    │
└─────────────────────────────────────────────┘
```

## Key Architectural Decisions

### 1. Database Schema for User Preferences

**Problem**: How to store user preferences for ML recommendations?

**Solution**: 
```sql
CREATE TABLE user_preferences (
    id SERIAL PRIMARY KEY,
    user_id INTEGER UNIQUE REFERENCES users(id),
    preferred_authors JSONB DEFAULT '[]',
    preferred_genres JSONB DEFAULT '[]',
    preferred_tags JSONB DEFAULT '[]',
    updated_at TIMESTAMP
);
```

**Rationale**:
- **JSONB columns** for flexible, evolving preferences
- PostgreSQL JSONB enables efficient querying and indexing
- Automatically updated from borrowing history and reviews
- Supports multi-faceted recommendations (authors, genres, tags)
- Can add new preference dimensions without schema migration

**Alternatives Considered**:
- ❌ Separate tables (normalized) - Too rigid, complex joins
- ❌ Simple text field - Harder to query and update
- ✅ JSONB - Best balance of flexibility and performance

### 2. Async Processing for LLM Operations

**Problem**: LLM operations are slow (5-30 seconds) and would block HTTP requests.

**Solution**: **Celery + Redis** for background task processing

**Implementation**:
```python
# Trigger async task
from app.application.tasks.llm_tasks import generate_book_summary
generate_book_summary.delay(book_id, content)

# Celery task
@celery_app.task(name="generate_book_summary")
def generate_book_summary(book_id: int, content: str) -> None:
    asyncio.run(_generate_summary_async(book_id, content))
```

**Workflow**:
```
1. User uploads book → API returns immediately (201 Created)
2. Upload triggers Celery task → Runs in background worker
3. Task calls Ollama LLM → Generates summary
4. Task updates database → Book.summary = generated_summary
5. User fetches book later → Summary is available
```

**Rationale**:
- **Non-blocking**: API responses remain fast
- **Scalable**: Can scale workers independently
- **Reliable**: Redis persistence, task retries
- **Observable**: Task status tracking

**Alternatives Considered**:
- ❌ Synchronous LLM calls - Timeouts, poor UX
- ❌ Threading - GIL limitations, not truly parallel
- ✅ Celery - Production-grade, battle-tested

### 3. ML Recommendation Strategy

**Problem**: Generate personalized book recommendations from limited data.

**Solution**: **Hybrid Filtering Approach**

#### Algorithm:
```python
def get_recommendations(user_id):
    # 1. Content-Based Filtering (70% weight)
    score += 3.0 if author in preferred_authors
    score += 1.5 if genre matches
    score += 1.0 if tags match
    
    # 2. Collaborative Filtering (30% weight)
    score += avg_rating_normalized * 0.3
    
    # 3. Ranking
    return top_k_books_by_score
```

#### Components:

**A. User Preference Modeling**
- Implicit signals: Borrowed books → Extract authors
- Explicit signals: Ratings and reviews
- Auto-update: Preferences evolve with user behavior

**B. Content-Based Filtering**
- Match book metadata (author, summary) with preferences
- Higher weight on author matching (users stick to favorite authors)
- NLP on summaries for genre/theme extraction

**C. Collaborative Filtering**
- Simple implementation: Average rating as popularity signal
- Future enhancement: User-user similarity matrix

**D. Cold Start Handling**
- New users: Recommend popular books (high average ratings)
- New books: Feature immediately (no waiting for ratings)

**Scalability**:
- Current: In-memory scoring (handles 1000s of books)
- Future: Vector embeddings + FAISS for semantic search

**Rationale**:
- Hybrid approach combines best of both worlds
- Content-based works even with new users
- Collaborative provides serendipitous discoveries
- Simple enough for demo, extensible for production

**Alternatives Considered**:
- ❌ Pure collaborative - Cold start problem
- ❌ Random recommendations - Poor user experience
- ✅ Hybrid - Balanced, practical

### 4. Storage Abstraction

**Problem**: Need flexibility to use local storage (dev) or S3 (production).

**Solution**: **Strategy Pattern** with `StorageProvider` interface

```python
class StorageProvider(ABC):
    @abstractmethod
    async def upload_file(self, file: BinaryIO, path: str) -> str: ...
    
    @abstractmethod
    async def download_file(self, path: str) -> bytes: ...
```

**Implementations**:
1. `MinIOStorageProvider` - S3-compatible object storage
2. `LocalStorageProvider` - Local filesystem

**Configuration Switching**:
```bash
# .env file
STORAGE_BACKEND=minio  # or "local"
```

**Dependency Injection**:
```python
# Container resolves at runtime
storage = Container.get_storage_provider()
```

**Rationale**:
- **Environment flexibility**: Dev uses local, prod uses MinIO
- **Testing**: Easy to mock storage
- **Vendor independence**: Can swap to AWS S3 without code changes
- **Cost efficiency**: Local for small deployments

### 5. LLM Provider Abstraction

**Problem**: Ollama requires specific hardware; need fallback for testing.

**Solution**: **Provider Pattern** with swappable implementations

```python
class LLMProvider(ABC):
    @abstractmethod
    async def generate_summary(self, content: str) -> str: ...
    
    @abstractmethod
    async def analyze_reviews(self, reviews: list[str]) -> str: ...
```

**Implementations**:
1. `OllamaLLMProvider` - Real Llama 3 inference
2. `MockLLMProvider` - Fake responses for testing

**Switching**:
```bash
LLM_PROVIDER=mock  # No GPU needed for demos
```

**Extensibility**:
```python
# Can easily add OpenAI, Anthropic, etc.
class OpenAILLMProvider(LLMProvider):
    async def generate_summary(self, content: str) -> str:
        return await openai.Completion.create(...)
```

## Data Flow Examples

### Example 1: Book Upload with Summary Generation

```
1. POST /books
   Input: title, author, file (multipart/form-data)
   
2. BookService.create_book()
   ├─ Upload file to storage (MinIO/Local)
   ├─ Create book record in database
   └─ Trigger Celery task: generate_book_summary.delay()
   
3. HTTP Response (201)
   Returns: Book object (summary=null)
   
4. [Background] Celery Worker
   ├─ Read book content
   ├─ Call Ollama LLM
   ├─ Generate summary
   └─ Update database: Book.summary = summary
   
5. GET /books/{id}
   Returns: Book object (summary=generated)
```

### Example 2: Review Submission with Analysis

```
1. POST /books/{id}/reviews
   Input: rating, comment
   
2. ReviewService.create_review()
   ├─ Check if user borrowed book (auth constraint)
   ├─ Create review in database
   └─ Trigger Celery task: analyze_book_reviews.delay()
   
3. HTTP Response (201)
   Returns: Review object
   
4. [Background] Celery Worker
   ├─ Fetch all reviews for book
   ├─ Call Ollama LLM for sentiment analysis
   ├─ Generate consensus summary
   └─ Update database: Book.review_analysis = consensus
   
5. GET /books/{id}/analysis
   Returns: { average_rating, consensus_summary }
```

## Security Architecture

### Authentication Flow

```
1. POST /auth/signup
   ├─ Hash password (bcrypt)
   ├─ Store user in database
   └─ Create user_preferences row
   
2. POST /auth/login
   ├─ Verify password (bcrypt.verify)
   ├─ Generate JWT token (HS256)
   └─ Return token
   
3. Authenticated Requests
   Header: Authorization: Bearer <token>
   ├─ Extract token
   ├─ Decode & validate JWT
   ├─ Extract user_id from payload
   └─ Inject user_id into endpoint
```

### Security Features

- **Password Hashing**: Bcrypt with automatic salt
- **JWT Tokens**: Stateless, signed with HS256
- **Token Expiration**: Configurable (default: 30 min)
- **Protected Routes**: All endpoints except auth require JWT
- **User Ownership**: Reviews/borrows tied to authenticated user

## Scalability Considerations

### Current Architecture Limits

| Component | Current | Bottleneck At | Solution |
|-----------|---------|---------------|----------|
| API | Single instance | ~1000 req/s | Load balancer + replicas |
| Database | PostgreSQL | ~10k conn | Connection pooling, read replicas |
| Celery | 1 worker | ~100 tasks/min | Horizontal scaling |
| Storage | MinIO | ~1PB | AWS S3 migration |
| LLM | Ollama | ~10 req/min | GPU cluster, cache results |

### Scaling Strategy

**Phase 1 (Current)**: Single server
- Handles 100-1000 users
- Docker Compose deployment

**Phase 2**: Horizontal scaling
- Multiple API instances (Nginx load balancer)
- Separate Celery workers
- PostgreSQL read replicas

**Phase 3**: Microservices
- Separate services: Auth, Books, Reviews, Recommendations
- Message queue (RabbitMQ/Kafka)
- Distributed tracing

## Testing Strategy

### Unit Tests
- Services with mocked repositories
- Repositories with in-memory database
- LLM providers with mock responses

### Integration Tests
- Full request → database → response
- Docker Compose test environment
- Test database isolation

### E2E Tests
- Complete user journeys
- Actual LLM calls (mock in CI)

## Future Enhancements

1. **Vector Search**: Book embeddings + FAISS for semantic search
2. **Real-time Updates**: WebSocket for live recommendations
3. **Advanced ML**: Deep learning recommendation models
4. **Multi-tenancy**: Support multiple libraries
5. **Analytics Dashboard**: Usage metrics, popular books
6. **GraphQL API**: Alternative to REST
7. **Caching Layer**: Redis for frequently accessed books

## Conclusion

LuminaLib demonstrates production-grade architecture with:
- ✅ Clean separation of concerns
- ✅ Swappable dependencies via DI
- ✅ Async-first design
- ✅ ML-powered recommendations
- ✅ AI content processing
- ✅ Comprehensive API

The architecture is **extensible**, **testable**, and **maintainable** - ready for real-world deployment.
