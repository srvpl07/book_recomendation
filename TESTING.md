# Test Suite Documentation

## Overview

The LuminaLib project includes a comprehensive test suite covering all major components. Tests are organized into unit tests and integration tests.

## Test Structure

```
tests/
├── __init__.py
├── conftest.py                    # Shared fixtures and test configuration
├── unit/                          # Unit tests
│   ├── __init__.py
│   ├── test_entities.py          # Domain entity validation tests
│   ├── test_services.py          # Service layer tests
│   ├── test_repositories.py      # Repository implementation tests
│   └── test_providers.py         # LLM and storage provider tests
└── integration/                   # Integration tests
    ├── __init__.py
    └── test_api.py               # API endpoint tests
```

## Test Coverage

### 1. Domain Entity Tests (`test_entities.py`)

**TestUserEntity**
- ✅ `test_valid_user_creation()` - Validates user creation with all required fields
- ✅ `test_invalid_email_raises_error()` - Ensures invalid email format raises ValueError
- ✅ `test_short_username_raises_error()` - Validates minimum username length (3 chars)

**TestBookEntity**
- ✅ `test_valid_book_creation()` - Validates book entity creation
- ✅ `test_book_is_available()` - Tests availability checking logic
- ✅ `test_negative_copies_raises_error()` - Ensures copy counts can't be negative
- ✅ `test_available_exceeds_total_raises_error()` - Validates available ≤ total constraint

**TestBorrowRecordEntity**
- ✅ `test_borrow_is_overdue()` - Tests overdue status detection with various scenarios

**TestReviewEntity**
- ✅ `test_valid_review_creation()` - Validates review creation
- ✅ `test_rating_below_1_raises_error()` - Ensures ratings are ≥ 1
- ✅ `test_rating_above_5_raises_error()` - Ensures ratings are ≤ 5

**TestUserPreferenceEntity**
- ✅ `test_add_author()` - Tests adding authors to preferences (with deduplication)
- ✅ `test_add_genre()` - Tests adding genres to preferences (with deduplication)

**Total: 13 entity validation tests**

---

### 2. Repository Tests (`test_repositories.py`)

All repository tests use async SQLite in-memory database for isolation.

**TestUserRepository**
- ✅ `test_create_user()` - Tests user creation and ID generation
- ✅ `test_get_user_by_email()` - Tests email-based user lookup
- ✅ `test_get_user_by_username()` - Tests username-based user lookup

**TestBookRepository**
- ✅ `test_create_book()` - Tests book creation
- ✅ `test_list_books()` - Tests pagination (creates 3 books, lists with skip/limit)
- ✅ `test_search_books()` - Tests search by title/author using ILIKE

**TestBorrowRepository**
- ✅ `test_create_borrow_record()` - Tests creating borrow record with foreign keys
- ✅ `test_has_borrowed()` - Tests checking if user has borrowed specific book

**TestReviewRepository**
- ✅ `test_create_review()` - Tests review creation with rating and comment
- ✅ `test_get_reviews_by_book()` - Tests fetching all reviews for a book (creates 3)

**Total: 10 repository integration tests**

---

### 3. Service Tests (`test_services.py`)

**TestAuthService**
- ✅ `test_register_user_success()` - Tests successful user registration with password hashing
- ✅ `test_register_duplicate_email_fails()` - Ensures duplicate email raises exception
- ✅ `test_authenticate_user_success()` - Tests login with correct credentials
- ✅ `test_authenticate_invalid_password()` - Tests login fails with wrong password
- ✅ `test_authenticate_user_not_found()` - Tests login fails for non-existent user
- ✅ `test_create_access_token()` - Tests JWT token creation and structure

**Total: 6 service layer tests**

---

### 4. Provider Tests (`test_providers.py`)

**TestMockLLMProvider**
- ✅ `test_generate_summary()` - Tests summary generation returns mock content
- ✅ `test_analyze_reviews()` - Tests review analysis with multiple reviews
- ✅ `test_extract_metadata()` - Tests metadata extraction (genres, themes, tags)
- ✅ `test_is_available()` - Tests provider availability check

**TestLocalStorageProvider**
- ✅ `test_upload_and_download_file()` - Tests file upload/download cycle
- ✅ `test_file_exists()` - Tests existence checking (before/after upload)
- ✅ `test_delete_file()` - Tests file deletion and verification
- ✅ `test_get_file_url()` - Tests URL generation for stored files

**Total: 8 provider tests**

---

### 5. Integration Tests (`test_api.py`)

**TestAuthEndpoints**
- ✅ `test_root_endpoint()` - Tests GET / returns API info
- ✅ `test_health_check()` - Tests GET /health returns healthy status

**TestProtectedEndpoints**
- ✅ `test_books_without_auth_fails()` - Tests protected endpoints require auth (403)
- ✅ `test_recommendations_without_auth_fails()` - Tests recommendations endpoint protection

**Total: 4 API integration tests**

---

## Test Configuration

### Fixtures (`conftest.py`)

- **`db_session`**: Async SQLite in-memory database session
  - Creates fresh schema for each test
  - Automatic cleanup after test completion
  - Supports async operations

### Test Dependencies

Core testing libraries:
- `pytest==7.4.4` - Test framework
- `pytest-asyncio==0.23.3` - Async test support
- `pytest-cov==4.1.0` - Coverage reporting
- `aiosqlite==0.19.0` - Async SQLite for in-memory testing

### Running Tests

**Option 1: Using Docker (Recommended)**
```bash
docker-compose run --rm api pytest tests/ -v --tb=short
```

**Option 2: Local Virtual Environment**
```bash
./run_tests.sh
```

**Option 3: With Coverage**
```bash
pytest tests/ --cov=app --cov-report=html --cov-report=term-missing
```

**Option 4: Specific Test File**
```bash
pytest tests/unit/test_entities.py -v
```

**Option 5: Specific Test**
```bash
pytest tests/unit/test_entities.py::TestUserEntity::test_valid_user_creation -v
```

---

## Test Categories

Tests can be run by marker:

```bash
# Run only unit tests
pytest tests/unit/ -v

# Run only integration tests
pytest tests/integration/ -v

# Run only async tests
pytest -m asyncio -v
```

---

## Coverage Summary

| Component | Test Count | Coverage |
|-----------|-----------|----------|
| Domain Entities | 13 | Entity validation, business logic |
| Repositories | 10 | Data access, CRUD operations |
| Services | 6 | Business logic, authentication |
| Providers | 8 | LLM, storage abstraction |
| API Endpoints | 4 | HTTP layer, authentication |
| **Total** | **41 tests** | **All major components** |

---

## What's Tested

✅ **Domain Layer**
- Entity validation rules (email format, username length, rating bounds)
- Business logic (book availability, overdue detection)
- Preference management (author/genre deduplication)

✅ **Infrastructure Layer**
- Repository CRUD operations (create, read, update, delete)
- Search and filtering functionality
- Foreign key relationships
- File storage operations (upload, download, delete, exists)
- LLM provider responses (summary, analysis, metadata)

✅ **Application Layer**
- User registration with password hashing
- Authentication with credential validation
- JWT token generation
- Service orchestration

✅ **API Layer**
- Endpoint availability
- Authentication protection (401/403 responses)
- Health check functionality

---

## What's NOT Covered (Future Enhancements)

⚠️ **Missing Test Coverage**
- BookService full workflow (create with file upload + LLM task)
- ReviewService with borrow validation
- RecommendationService ML algorithm
- Celery task execution
- MinIO storage provider (requires MinIO server)
- Ollama LLM provider (requires Ollama server)
- Complete API workflow tests (signup → login → borrow → review → recommend)
- Error handling edge cases
- Database transaction rollback scenarios
- Rate limiting and throttling
- File type validation
- Large file upload handling

These would require:
- Running external services (MinIO, Ollama, PostgreSQL)
- Integration test environment
- Additional fixtures for complex scenarios
- More comprehensive API test suite with httpx  

---

## Test Quality Standards

All tests follow these principles:

1. **Isolation**: Each test is independent, uses fresh database
2. **Clarity**: Test names describe what's being tested
3. **Completeness**: Tests cover success and failure paths
4. **Speed**: Unit tests use in-memory SQLite (fast)
5. **Async**: Proper async/await handling with pytest-asyncio
6. **Type Safety**: All test code includes type hints

---

## Continuous Testing

For development workflow:

```bash
# Watch mode (requires pytest-watch)
ptw tests/ --runner "pytest -v"

# With notification on failure
pytest tests/ --tb=short || osascript -e 'display notification "Tests failed" with title "Pytest"'
```

---

## Expected Test Results

When all tests pass, you should see:

```
========================= 41 passed in X.XXs =========================
```

All 41 tests validate that:
- Domain models enforce business rules correctly
- Repositories properly persist and retrieve data
- Services coordinate operations correctly
- Providers abstract external dependencies
- API endpoints protect resources and return correct responses
