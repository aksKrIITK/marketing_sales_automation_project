# System Architecture

## Overview

This is a production-grade, modular backend system for multi-channel marketing and sales automation. The architecture follows SOLID principles and design patterns to ensure loose coupling, scalability, and maintainability.

## Design Principles

### 1. Loose Coupling
- **Abstract Base Channel**: All channels inherit from `BaseChannel` abstract class
- **Factory Pattern**: `ChannelFactory` creates channel instances without tight coupling
- **Dependency Injection**: FastAPI's `Depends()` for dependency management
- **Interface Segregation**: Each channel implements only what it needs

### 2. Modularity
- **Channel Modules**: Each channel (WhatsApp, Email, LinkedIn) is a separate module
- **Service Layer**: Business logic separated from API routes
- **Schema Layer**: Pydantic models for request/response validation
- **Model Layer**: SQLAlchemy models for database operations

### 3. Security
- **Encrypted Credentials**: All channel credentials encrypted at rest using Fernet
- **JWT Authentication**: Secure token-based authentication
- **Password Hashing**: Bcrypt for password storage
- **Input Validation**: Pydantic schemas validate all inputs

### 4. Scalability
- **Async I/O**: All operations use async/await for non-blocking I/O
- **Connection Pooling**: Database connection pooling configured
- **Background Tasks**: Support for Celery/Redis (infrastructure ready)
- **Stateless Design**: API is stateless for horizontal scaling

## Architecture Layers

```
┌─────────────────────────────────────────┐
│         API Layer (FastAPI)             │
│  - Routes (auth, channels, messages)    │
│  - Request/Response handling            │
└─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────┐
│         Schema Layer (Pydantic)          │
│  - Request validation                   │
│  - Response serialization               │
└─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────┐
│         Service Layer                    │
│  - Business logic                       │
│  - Channel Factory                      │
│  - Message Service                      │
└─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────┐
│         Channel Layer (Abstract)         │
│  - BaseChannel (interface)               │
│  - WhatsAppService                      │
│  - EmailService                         │
│  - LinkedInService                      │
└─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────┐
│         Model Layer (SQLAlchemy)         │
│  - Database models                      │
│  - Relationships                        │
└─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────┐
│         Database (MySQL)                 │
└─────────────────────────────────────────┘
```

## Component Details

### 1. Channel Abstraction

**BaseChannel** (`app/channels/base_channel.py`)
- Abstract base class defining the interface all channels must implement
- Methods:
  - `send_message()`: Send message through channel
  - `validate_credentials()`: Validate channel credentials
  - `get_message_status()`: Get delivery status
  - `test_connection()`: Test API connection

**Channel Implementations**
- `WhatsAppService`: Uses Twilio API
- `EmailService`: Uses SMTP
- `LinkedInService`: Uses LinkedIn API

### 2. Factory Pattern

**ChannelFactory** (`app/services/channel_factory.py`)
- Creates channel service instances based on channel type
- Decrypts credentials before passing to channel
- Supports dynamic channel registration
- Returns `None` for unsupported channel types

### 3. Service Layer

**MessageService** (`app/services/message_service.py`)
- Orchestrates message sending
- Creates channel service via factory
- Manages message status in database
- Handles errors and updates message records

### 4. Database Models

**Core Models:**
- `User`: Authentication and authorization
- `Channel`: Channel configuration
- `ChannelCredential`: Encrypted credentials
- `Message`: Message tracking
- `MessageTemplate`: Reusable templates
- `Campaign`: Campaign management
- `CampaignRecipient`: Campaign recipients

### 5. API Routes

**Versioned API** (`app/api/v1/`)
- `/auth`: Authentication (register, login, me)
- `/channels`: Channel management (CRUD, test, activate/deactivate)
- `/messages`: Message operations (send, get, list, update status)
- `/campaigns`: Campaign management (placeholder)

## Data Flow

### Sending a Message

```
1. Client → POST /api/v1/messages
2. API Route → Validate request (Pydantic schema)
3. MessageService → Get channel from database
4. ChannelFactory → Create channel service instance
5. Channel Service → Decrypt credentials
6. Channel Service → Call external API (Twilio/SMTP/LinkedIn)
7. Channel Service → Return response
8. MessageService → Update database with status
9. API Route → Return response to client
```

### Adding a New Channel

```
1. Add channel type to ChannelType enum
2. Create channel service class (inherit BaseChannel)
3. Implement required methods
4. Register in ChannelFactory._channel_classes
5. Done! No changes needed to other parts
```

## Security Architecture

### Credential Encryption
- All channel credentials encrypted using Fernet (symmetric encryption)
- Encryption key stored in environment variable
- Credentials decrypted only when creating channel service instance

### Authentication Flow
```
1. User registers → Password hashed with bcrypt
2. User logs in → Credentials verified
3. JWT token generated → Contains user ID
4. Token included in requests → Validated on each request
5. User retrieved from database → Attached to request context
```

## Scalability Considerations

### Horizontal Scaling
- Stateless API design (no session storage)
- Database connection pooling
- Redis for shared state (if needed)

### Vertical Scaling
- Async I/O for concurrent requests
- Connection pooling limits
- Background task queue (Celery ready)

### Database Optimization
- Indexed fields (channel_id, recipient, status)
- Foreign key relationships
- JSON columns for flexible metadata

## Extension Points

### Adding New Channels
1. Extend `ChannelType` enum
2. Create service class inheriting `BaseChannel`
3. Register in factory
4. No other code changes needed

### Adding Features
- **Templates**: Use Jinja2 (already in dependencies)
- **Scheduling**: Use Celery (infrastructure ready)
- **Webhooks**: Add webhook routes for delivery status
- **Analytics**: Add analytics service layer

## Technology Stack

- **Framework**: FastAPI (async, type hints, auto docs)
- **Database**: MySQL 8.0 (production-ready, ACID)
- **ORM**: SQLAlchemy 2.0 (async support)
- **Migrations**: Alembic
- **Validation**: Pydantic
- **Security**: JWT, bcrypt, Fernet
- **Containerization**: Docker & Docker Compose
- **Background Tasks**: Celery + Redis (ready)

## Best Practices Implemented

✅ Separation of Concerns
✅ Dependency Injection
✅ Interface Segregation
✅ Single Responsibility Principle
✅ Open/Closed Principle (extend via inheritance)
✅ Don't Repeat Yourself (DRY)
✅ Configuration via Environment Variables
✅ Error Handling
✅ Input Validation
✅ Type Hints
✅ Documentation (OpenAPI/Swagger)

## Future Enhancements

- [ ] Rate limiting middleware
- [ ] Prometheus metrics
- [ ] Structured logging
- [ ] Webhook support
- [ ] Message queuing (Celery)
- [ ] Caching layer (Redis)
- [ ] API versioning strategy
- [ ] Comprehensive test suite
- [ ] CI/CD pipeline
- [ ] Monitoring and alerting
