# Quick Start Guide

## Prerequisites
- Docker and Docker Compose installed
- Git (optional)

## Setup Steps

### 1. Clone and Navigate
```bash
cd marketing_sales_automation_project
```

### 2. Configure Environment
```bash
# Copy the example environment file
cp env.example .env

# Edit .env and set:
# - Database credentials
# - Channel API keys (Twilio, SMTP, LinkedIn)
# - Generate encryption key:
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
# Add the output to ENCRYPTION_KEY in .env
```

### 3. Start Services
```bash
docker-compose up -d
```

### 4. Run Migrations
```bash
docker-compose exec api alembic upgrade head
```

### 5. Access API
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

## First Steps

### 1. Register a User
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "username": "admin",
    "password": "admin123",
    "full_name": "Admin User"
  }'
```

### 2. Login
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"
```

Save the `access_token` from the response.

### 3. Create a Channel (Example: Email)
```bash
curl -X POST "http://localhost:8000/api/v1/channels" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Gmail SMTP",
    "channel_type": "email",
    "description": "Gmail email channel",
    "credentials": [
      {
        "credential_key": "smtp_host",
        "credential_value": "smtp.gmail.com"
      },
      {
        "credential_key": "smtp_port",
        "credential_value": "587"
      },
      {
        "credential_key": "smtp_user",
        "credential_value": "your_email@gmail.com"
      },
      {
        "credential_key": "smtp_password",
        "credential_value": "your_app_password"
      },
      {
        "credential_key": "email_from",
        "credential_value": "your_email@gmail.com"
      }
    ]
  }'
```

### 4. Test Channel
```bash
curl -X POST "http://localhost:8000/api/v1/channels/1/test" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 5. Send a Message
```bash
curl -X POST "http://localhost:8000/api/v1/messages" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "channel_id": 1,
    "recipient": "recipient@example.com",
    "subject": "Test Email",
    "body": "This is a test message from Marketing Automation API"
  }'
```

## Troubleshooting

### Database Connection Issues
- Ensure MySQL container is running: `docker-compose ps`
- Check database logs: `docker-compose logs db`

### API Not Starting
- Check API logs: `docker-compose logs api`
- Verify environment variables in `.env`

### Migration Errors
- Ensure database is running
- Check `DATABASE_URL` in `.env`
- Try: `docker-compose exec api alembic downgrade -1` then `alembic upgrade head`

## Next Steps
- Read the full [README.md](README.md) for detailed documentation
- Explore API documentation at http://localhost:8000/docs
- Set up additional channels (WhatsApp, LinkedIn)
- Configure production settings
