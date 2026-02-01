# Marketing Sales Automation Backend

A production-grade, modular backend system for multi-channel marketing and sales automation supporting WhatsApp, Email, and LinkedIn channels. Built with FastAPI, MySQL, and designed for scalability, security, and loose coupling.

## 🏗️ Architecture

### Design Principles

- **Loose Coupling**: Abstract base channel interface allows easy addition of new channels
- **Modularity**: Each channel is a separate module with its own service, models, and routes
- **Security**: Encrypted credentials, JWT authentication, and secure API design
- **Scalability**: Async I/O, connection pooling, and background task support
- **Extensibility**: Factory pattern for channel creation, easy to add new channels

### Project Structure

```
marketing_sales_automation_project/
├── app/
│   ├── api/              # API routes
│   │   └── v1/          # API version 1
│   ├── channels/        # Channel implementations
│   │   ├── base_channel.py  # Abstract base class
│   │   ├── whatsapp/
│   │   ├── email/
│   │   └── linkedin/
│   ├── core/            # Core configuration and security
│   ├── db/              # Database configuration
│   ├── models/          # SQLAlchemy models
│   ├── schemas/         # Pydantic schemas
│   ├── services/        # Business logic services
│   └── main.py          # FastAPI application
├── alembic/             # Database migrations
├── docker-compose.yml   # Docker services
├── Dockerfile           # Application container
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## 🚀 Features

### Supported Channels

1. **WhatsApp** - Using Twilio API
2. **Email** - Using SMTP
3. **LinkedIn** - Using LinkedIn API

### Core Features

- ✅ Multi-channel message sending
- ✅ Channel management with encrypted credentials
- ✅ Message tracking and status updates
- ✅ User authentication (JWT)
- ✅ RESTful API with OpenAPI documentation
- ✅ Database migrations (Alembic)
- ✅ Docker support
- ✅ Health checks and monitoring endpoints

## 📋 Prerequisites

- Python 3.11+
- MySQL 8.0+
- Redis (for background tasks)
- Docker & Docker Compose (optional)

## 🛠️ Installation

### Using Docker (Recommended)

1. Clone the repository:
```bash
git clone <repository-url>
cd marketing_sales_automation_project
```

2. Copy environment file:
```bash
cp .env.example .env
```

3. Edit `.env` with your configuration:
   - Database credentials
   - Channel API keys (Twilio, SMTP, LinkedIn)
   - Security keys (SECRET_KEY, ENCRYPTION_KEY)

4. Generate encryption key:
```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```
Add the output to `ENCRYPTION_KEY` in `.env`

5. Start services:
```bash
docker-compose up -d
```

6. Run database migrations:
```bash
docker-compose exec api alembic upgrade head
```

The API will be available at `http://localhost:8000`

### Manual Installation

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up MySQL database:
```sql
CREATE DATABASE marketing_automation;
CREATE USER 'app_user'@'localhost' IDENTIFIED BY 'app_password';
GRANT ALL PRIVILEGES ON marketing_automation.* TO 'app_user'@'localhost';
FLUSH PRIVILEGES;
```

4. Configure environment variables (copy `.env.example` to `.env` and edit)

5. Run migrations:
```bash
alembic upgrade head
```

6. Start the server:
```bash
uvicorn app.main:app --reload
```

## 📚 API Documentation

Once the server is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔐 Authentication

### Register a User

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "testuser",
    "password": "securepassword",
    "full_name": "Test User"
  }'
```

### Login

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testuser&password=securepassword"
```

Use the returned `access_token` in subsequent requests:
```bash
Authorization: Bearer <access_token>
```

## 📨 Usage Examples

### Create a Channel

```bash
curl -X POST "http://localhost:8000/api/v1/channels" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My WhatsApp Channel",
    "channel_type": "whatsapp",
    "description": "Primary WhatsApp channel",
    "credentials": [
      {
        "credential_key": "account_sid",
        "credential_value": "your_twilio_account_sid"
      },
      {
        "credential_key": "auth_token",
        "credential_value": "your_twilio_auth_token"
      },
      {
        "credential_key": "whatsapp_number",
        "credential_value": "whatsapp:+14155238886"
      }
    ]
  }'
```

### Send a Message

```bash
curl -X POST "http://localhost:8000/api/v1/messages" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "channel_id": 1,
    "recipient": "whatsapp:+1234567890",
    "body": "Hello from Marketing Automation!",
    "subject": "Test Message"
  }'
```

### Test Channel Connection

```bash
curl -X POST "http://localhost:8000/api/v1/channels/1/test" \
  -H "Authorization: Bearer <token>"
```

## 🔧 Adding a New Channel

To add a new channel (e.g., SMS, Telegram):

1. **Add channel type to enum**:
   ```python
   # app/models/channel.py
   class ChannelType(str, enum.Enum):
       # ... existing channels
       SMS = "sms"
   ```

2. **Create channel service**:
   ```python
   # app/channels/sms/service.py
   from app.channels.base_channel import BaseChannel
   
   class SMSService(BaseChannel):
       @property
       def channel_type(self) -> ChannelType:
           return ChannelType.SMS
       
       async def send_message(self, request: SendMessageRequest) -> SendMessageResponse:
           # Implement SMS sending logic
           pass
       
       # Implement other required methods...
   ```

3. **Register in factory**:
   ```python
   # app/services/channel_factory.py
   from app.channels.sms.service import SMSService
   
   _channel_classes = {
       # ... existing
       ChannelType.SMS: SMSService,
   }
   ```

That's it! The new channel is now integrated.

## 🗄️ Database Migrations

Create a new migration:
```bash
alembic revision --autogenerate -m "Description of changes"
```

Apply migrations:
```bash
alembic upgrade head
```

Rollback:
```bash
alembic downgrade -1
```

## 🐳 Docker Commands

Start services:
```bash
docker-compose up -d
```

View logs:
```bash
docker-compose logs -f api
```

Stop services:
```bash
docker-compose down
```

Stop and remove volumes:
```bash
docker-compose down -v
```

## 🔒 Security Best Practices

1. **Never commit `.env` file** - It contains sensitive credentials
2. **Use strong SECRET_KEY** - Generate with: `openssl rand -hex 32`
3. **Encrypt credentials** - All channel credentials are encrypted at rest
4. **Use HTTPS in production** - Configure reverse proxy (nginx/traefik)
5. **Rate limiting** - Implement rate limiting middleware
6. **Input validation** - All inputs are validated via Pydantic schemas

## 📊 Monitoring

- Health check: `GET /health`
- API metrics: Available via Prometheus (to be implemented)
- Logging: Structured logging with structlog

## 🧪 Testing

Run tests (when implemented):
```bash
pytest
```

## 🚀 Production Deployment

1. Set `DEBUG=False` in `.env`
2. Use production database (not SQLite)
3. Configure proper CORS origins
4. Set up SSL/TLS
5. Use environment-specific secrets management
6. Configure proper logging and monitoring
7. Set up backup strategy for database

## 📝 Environment Variables

See `.env.example` for all available configuration options.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

[Specify your license here]

## 🆘 Support

For issues and questions, please open an issue on GitHub.

## 🎯 Roadmap

- [ ] Background task processing (Celery)
- [ ] Message templates with variables
- [ ] Campaign management
- [ ] Webhook support for delivery status
- [ ] Rate limiting middleware
- [ ] Prometheus metrics
- [ ] Comprehensive test suite
- [ ] API rate limiting per user/channel
- [ ] Message scheduling
- [ ] Analytics and reporting
