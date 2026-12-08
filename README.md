# SQL Injection Security Training Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python 3.13+](https://img.shields.io/badge/python-3.13+-blue.svg)](https://www.python.org/downloads/)
[![Flask 3.1](https://img.shields.io/badge/Flask-3.1-orange.svg)](https://flask.palletsprojects.com/)
[![SQLAlchemy 2.0](https://img.shields.io/badge/SQLAlchemy-2.0-green.svg)](https://www.sqlalchemy.org/)

> A professional-grade security training platform for learning SQL injection vulnerabilities and prevention techniques.

## 🎯 Overview

This repository contains **two separate applications** for comprehensive SQL injection education:

### Secure Public Application
A production-ready educational portal with:
- ✅ Secure authentication with PBKDF2-SHA256 password hashing
- ✅ CSRF protection with Flask-WTF
- ✅ Rate limiting with Flask-Limiter
- ✅ Parameterized queries using SQLAlchemy ORM
- ✅ 6 learning modules, 12 lessons, 12 exercises
- ✅ Quiz system with progress tracking

### Vulnerable Lab (Docker)
A containerized, intentionally vulnerable application for hands-on practice:
- ✅ 5 educational exercises demonstrating SQL injection techniques
- ✅ Docker containerization with full security hardening
- ✅ Non-root user, read-only filesystem, capabilities dropped
- ✅ Localhost-only binding (127.0.0.1:5001)
- ✅ Isolated Docker network
- ✅ Resource limits enforced

---

## 📊 Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                       USER BROWSER                              │
└─────────────────────────────────────────────────────────────────┘
                                   │
         ┌─────────────────────────┼─────────────────────────┐
         ▼                         ▼                         ▼
┌──────────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│   SECURE APP         │  │  VULNERABLE LAB  │  │   DOCUMENTATION  │
│   Port: 5000         │  │  Port: 5001      │  │   md files     │
│   - Flask 3.1        │  │  - Docker        │  │                │
│   - SQLAlchemy ORM   │  │  - SQLite        │  │                │
│   - Password hash    │  │  - Python 3.13   │  │                │
│   - CSRF protection  │  │  - Security      │  │                │
│   - Rate limiting    │  │  - Hardening     │  │                │
└──────────────────────┘  └──────────────────┘  └──────────────────┘
         │                        │
         ▼                        ▼
┌──────────────────────┐  ┌──────────────────┐
│  PostgreSQL/MySQL    │  │  isolated SQLite │
│  (production)        │  │  (localhost only)│
└──────────────────────┘  └──────────────────┘
```

---

## 🛠️ Technology Stack

### Secure Application
| Layer | Technology |
|-------|------------|
| **Framework** | Flask 3.1.0 |
| **ORM** | SQLAlchemy 2.0.37 |
| **Authentication** | Flask-Login 0.6.3 |
| **CSRF Protection** | Flask-WTF 1.3.0 |
| **Rate Limiting** | Flask-Limiter 4.1.1 |
| **Password Hashing** | Werkzeug (PBKDF2-SHA256) |
| **Testing** | pytest 9.2.0 |

### Vulnerable Lab
| Component | Technology |
|-----------|------------|
| **Framework** | Flask 3.1.0 |
| **Database** | SQLite 3 |
| **Container** | Docker 29.10.1 |
| **OS Base** | Python 3.13-slim |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.13+
- Docker Desktop (for vulnerable lab)
- PostgreSQL or MySQL (for production deployment)

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Secure Application

```bash
# Initialize database
python -m secure_app.init_db

# Run development server
python app.py

# Access at: http://127.0.0.1:5000
```

### Vulnerable Lab (Docker)

```bash
cd vulnerable_lab

# Build and start
docker-compose up --build

# Access at: http://127.0.0.1:5001

# Stop
docker-compose down
```

---

## 📚 Learning Modules

### Secure Application Curriculum

1. **SQL Injection Fundamentals**
   - What is SQL Injection?
   - Types of SQL injection
   - How databases work

2. **Authentication Bypass**
   - How SQL injection bypasses authentication
   - Common bypass payloads
   - Prevention techniques

3. **Union-Based Injection**
   - UNION SELECT syntax
   - Column enumeration
   - Data extraction

4. **Blind SQL Injection**
   - Boolean-based extraction
   - Time-based extraction
   - Error-based extraction

5. **Advanced Injection Techniques**
   - Time-based injection
   - Error-based extraction
   - Database enumeration

6. **Secure Coding Practices**
   - Parameterized queries
   - Input validation
   - ORM security
   - Defense in depth

---

## 🔒 Security Architecture

### Secure Application Security Controls

| Control | Implementation |
|---------|---------------|
| **Password Hashing** | PBKDF2-SHA256 (310,000 iterations) |
| **CSRF Protection** | Flask-WTF tokens on all forms |
| **Rate Limiting** | 200/day, 50/hour default |
| **Input Validation** | WTForms validators |
| **SQL Injection Prevention** | SQLAlchemy ORM (parameterized queries) |
| **Session Security** | HttpOnly, SameSite=Lax cookies |
| **Error Handling** | Generic error messages |

### Vulnerable Lab Security

| Control | Status | Purpose |
|---------|--------|---------|
| Non-root user | ✅ | `appuser` |
| Read-only filesystem | ✅ | Prevents persistence |
| no-new-privileges | ✅ | Blocks privilege escalation |
| Capabilities dropped | ✅ | All capabilities removed |
| Localhost binding | ✅ | 127.0.0.1:5001 only |
| Isolated network | ✅ | Private Docker network |
| Resource limits | ✅ | 0.5 CPU, 512MB |

---

## 🧪 Testing

### Run Tests

```bash
# All tests
pytest tests/ -v

# Specific test
pytest tests/test_auth.py::test_password_hashing -v

# With coverage
pytest tests/ --cov=secure_app
```

### Test Results

```
8 passed, 13 warnings in 30.93s
```

### Test Coverage
- User registration
- User login
- Password hashing
- Session management
- CSRF protection
- Rate limiting
- Duplicate prevention

---

## 📖 Documentation

| Document | Description |
|----------|-------------|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Architecture diagrams and stack |
| [SECURITY_MODEL.md](SECURITY_MODEL.md) | Security boundaries and controls |
| [SECURITY_REVIEW.md](SECURITY_REVIEW.md) | Security verification report |
| [LOCAL_LAB_GUIDE.md](LOCAL_LAB_GUIDE.md) | Vulnerable lab usage guide |
| [DOCKER_SECURITY.md](DOCKER_SECURITY.md) | Docker hardening details |
| [DOCKER_VERIFICATION.md](DOCKER_VERIFICATION.md) | Docker verification evidence |
| [DEPLOYMENT.md](DEPLOYMENT.md) | Deployment instructions |
| [TESTING.md](TESTING.md) | Testing documentation |
| [FINAL_SUMMARY.md](FINAL_SUMMARY.md) | Project summary |

---

## 🚢 Deployment

### Recommended Platforms

| Platform | Status | Notes |
|----------|--------|-------|
| **Render** | ✅ Recommended | Native Flask support |
| **Railway** | ✅ Recommended | Excellent Flask support |
| **Vercel** | ❌ Not suitable | Serverless, no Flask |

### Production Deployment (Render)

```bash
# Install Render CLI
curl -fsSL https://render.com/install.sh | sh

# Login and deploy
render login
render init
render create web
render deploy
```

### Environment Variables

```bash
# Required for production
export FLASK_ENV=production
export SECRET_KEY=$(openssl rand -hex 32)
export DATABASE_URL=postgresql://user:pass@host:5432/database

# Security settings
export SESSION_COOKIE_SECURE=True
export SESSION_COOKIE_HTTPONLY=True
export SESSION_COOKIE_SAMESITE=Strict
```

### Docker Deployment

```bash
cd vulnerable_lab
docker-compose up -d
```

---

## 📋 Files Structure

```
Sqli-security/
├── app.py                          # Secure app entry point
├── requirements.txt                # Dependencies
├── init_db.py                      # Original init script
├── .gitignore                      # Git ignore rules
├── secure_app/                     # Secure application
│   ├── __init__.py
│   ├── config.py
│   ├── models.py
│   ├── forms.py
│   ├── routes.py
│   ├── init_db.py
│   └── templates/
├── vulnerable_lab/                 # Vulnerable application
│   ├── Dockerfile
│   ├── docker-compose.yml
│   ├── app.py
│   ├── init_db.py
│   ├── requirements.txt
│   └── templates/
├── tests/                          # Automated tests
│   ├── conftest.py
│   └── test_auth.py
├── NOTES                           # Educational walkthroughs
├── ARCHITECTURE.md
├── PROJECT_AUDIT.md
├── SECURITY_MODEL.md
├── SECURITY_REVIEW.md
├── LOCAL_LAB_GUIDE.md
├── DOCKER_SECURITY.md
├── DOCKER_VERIFICATION.md
├── DEPLOYMENT.md
├── TESTING.md
├── PHASE2_REPORT.md
├── PHASE3_REPORT.md
├── PHASE4_REPORT.md
└── FINAL_SUMMARY.md
```

---

## ⚠️ Responsible Use Disclaimer

### Vulnerable Lab Warning
> ⚠️ **WARNING**: The vulnerable lab contains intentionally vulnerable code for educational purposes only.

- **DO NOT** expose to public networks
- **DO NOT** use for unauthorized testing
- **DO NOT** deploy to production
- **ONLY** use on localhost (127.0.0.1)
- **ONLY** for authorized security training

### Educational Use Only
This platform is designed for:
- ✅ Learning SQL injection concepts
- ✅ Practicing security testing techniques
- ✅ Understanding secure coding practices
- ✅ Preparing for security certifications

**This is NOT a production security tool.**

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Development Guidelines

- Write tests for new functionality
- Follow Python PEP 8 style guidelines
- Update documentation as needed
- Run all tests before committing

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👤 Author

**Mouz Ishaq**  
GitHub: [@mouzkhan](https://github.com/mouzkhan)

---

## 🙏 Acknowledgments

- Flask community for excellent framework
- SQLAlchemy team for ORM
- Bootstrap team for UI framework
- Font Awesome for icons
- Security community for educational resources

---

## 📞 Support

For questions or issues:
- Open an issue on GitHub
- Check the documentation
- Review the educational walkthroughs in `NOTES`

---

*End of README*
