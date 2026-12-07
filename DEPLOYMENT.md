# Deployment Guide

## Platform Compatibility

### Secure Application

| Platform | Flask Support | Recommended | Notes |
|----------|---------------|-------------|-------|
| **Render** | ✅ Native | ✅ Yes | Best Flask support, PostgreSQL |
| **Railway** | ✅ Native | ✅ Yes | Good Flask support, PostgreSQL |
| **Vercel** | ❌ No | ❌ No | Serverless platform, Flask not supported |
| **Heroku** | ✅ Yes | ⚠️ Deprecated | Legacy platform |
| **AWS/GCP/Azure** | ✅ Yes | ⚠️ Complex | Requires manual setup |

### Vulnerable Lab

| Deployment Type | Recommended | Notes |
|----------------|-------------|-------|
| **Local Docker** | ✅ Yes | Local development only |
| **Production** | ❌ Never | Contains intentional vulnerabilities |

---

## Deployment to Render

### Prerequisites

- Render account
- GitHub repository
- Database credential

### Steps

#### 1. Create Web Service

```bash
# Login to Render CLI
render login

# Initialize service
render init
```

#### 2. Configure Service

**render.yaml**:
```yaml
services:
  - type: web
    name: sqli-training
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: gunicorn -w 4 -b 0.0.0.0:$PORT app:app
    envVars:
      - key: FLASK_ENV
        value: production
      - key: SECRET_KEY
        generateValue: true
      - key: DATABASE_URL
        fromDatabase:
          name: sqli-db
          property: connectionString
```

#### 3. Create PostgreSQL Database

```bash
render create database sqli-db \
  --region oregon \
  --version 15 \
  --plan starter
```

#### 4. Deploy

```bash
render deploy
```

### Environment Variables

```bash
# Required
FLASK_ENV=production
SECRET_KEY=<generate-secure-random-key>
DATABASE_URL=<postgresql-connection-string>

# Optional
SESSION_COOKIE_SECURE=True
PERMANENT_SESSION_LIFETIME=3600
```

---

## Deployment to Railway

### Steps

#### 1. Install Railway CLI

```bash
curl -fsSL https://railway.com/install.sh | sh
railway login
```

#### 2. Create Project

```bash
railway init
railway up
```

#### 3. Add PostgreSQL

```bash
railway add --database postgres --name sqli-db
```

#### 4. Configure

**railway.json**:
```json
{
  "build": {
    "dockerfile": "Dockerfile.railway"
  },
  "deploy": {
    "startCommand": "gunicorn -w 4 -b 0.0.0.0:$PORT app:app"
  }
}
```

**Dockerfile.railway**:
```dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:$PORT", "app:app"]
```

#### 5. Deploy

```bash
railway up
```

---

## Deployment to Docker (Self-Hosted)

### Prerequisites

- Docker installed
- PostgreSQL database

### docker-compose.yml

```yaml
version: '3.8'

services:
  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - FLASK_ENV=production
      - SECRET_KEY=${SECRET_KEY}
      - DATABASE_URL=postgresql://user:pass@db:5432/sqli
    depends_on:
      - db
    restart: unless-stopped

  db:
    image: postgres:15
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
      - POSTGRES_DB=sqli
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

### Dockerfile

```dockerfile
FROM python:3.13-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN useradd -m -u 1000 appuser
USER appuser

EXPOSE 8000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:8000", "app:app"]
```

### Deploy

```bash
docker-compose up -d
```

---

## Configuration for Production

### Environment Variables

```bash
# Required for production
export FLASK_ENV=production
export SECRET_KEY=$(openssl rand -hex 32)
export DATABASE_URL=postgresql://user:password@host:5432/database

# Security settings
export SESSION_COOKIE_SECURE=True
export SESSION_COOKIE_HTTPONLY=True
export SESSION_COOKIE_SAMESITE=Strict
export WTF_CSRF_TIME_LIMIT=3600

# Rate limiting (Redis)
export RATELIMIT_STORAGE_URL=redis://localhost:6379
```

### Production Requirements

Update `requirements.txt`:

```txt
Flask==3.1.0
Jinja2==3.1.6
Werkzeug==3.1.6
SQLAlchemy==2.0.37
flask-sqlalchemy==3.1.1
flask-login==0.6.3
flask-wtf==1.3.0
flask-limiter==4.1.1
gunicorn==21.2.0
psycopg2-binary==2.9.9
pytest==9.2.0
pytest-flask==1.3.0
```

---

## Security Checklist

### Before Deployment

- [ ] HTTPS enabled (SESSION_COOKIE_SECURE=True)
- [ ] SECRET_KEY from environment (not hardcoded)
- [ ] DATABASE_URL from environment
- [ ] Rate limiting configured (Redis)
- [ ] CSRF protection enabled
- [ ] Input validation on all forms
- [ ] Password hashing verified
- [ ] Parameterized queries confirmed
- [ ] Error handling set to generic
- [ ] No sensitive data in logs

### Database Security

- [ ] PostgreSQL/MySQL (not SQLite in production)
- [ ] SSL/TLS enabled
- [ ] Strong password
- [ ] Minimal privileges for app user
- [ ] Backup configured

### Monitoring

- [ ] Error logging configured
- [ ] Performance monitoring
- [ ] Security event logging
- [ ] Log rotation

---

## Local Development

### Secure Application

```bash
# Install dependencies
pip install -r requirements.txt

# Initialize database
python -m secure_app.init_db

# Run development server
python app.py
```

### Vulnerable Lab

```bash
# Initialize database
cd vulnerable_lab
python init_db.py

# Run development server
python app.py

# Or with Docker
docker-compose up
```

---

## Troubleshooting

### Deployment Issues

**Build fails:**
```bash
# Check Python version
python --version

# Check dependencies
pip install -r requirements.txt --dry-run
```

**Database connection fails:**
```bash
# Verify environment variable
echo $DATABASE_URL

# Test connection
psql $DATABASE_URL -c "SELECT 1"
```

**500 errors:**
```bash
# Check logs
render logs sqli-training

# Enable debug (temporary)
export FLASK_DEBUG=1
```

### Performance Optimization

**Add Gunicorn configuration:**

```python
# gunicorn_config.py
workers = 4
threads = 2
timeout = 30
keepalive = 5
accesslog = '-'
errorlog = '-'
loglevel = 'info'
```

---

## Post-Deployment

### Verify Deployment

1. Visit https://your-app.render.com
2. Test registration
3. Test login
4. Test dashboard
5. Verify database connection

### Update Domain

```bash
# Add custom domain
render domains add yourdomain.com
```

### SSL Certificate

- Automatically provisioned by Render
- Auto-renewal enabled
- No action required

---

## Maintenance

### Daily

- Monitor logs for errors
- Check database size

### Weekly

- Review logs for suspicious activity
- Backup database

### Monthly

- Update dependencies
- Security audit

---

## Backup Strategy

### Render/Railway

```bash
# Export database
railway variables get DATABASE_URL
pg_dump $DATABASE_URL > backup.sql
```

### Self-Hosted

```bash
docker exec db pg_dump -U user sqli > backup.sql
```

---

## Rollback

### Render

```bash
# List deployments
render deployments

# Rollback
render deployments rollback <deployment-id>
```

### Railway

```bash
# List deployments
railway logs

# Redeploy previous version
railway up --revision <revision-id>
```

---

## Support

- Render Docs: https://render.com/docs
- Railway Docs: https://docs.railway.com
- Flask Docs: https://flask.palletsprojects.com

---

*End of Deployment Guide*
