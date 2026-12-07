# SQL Injection Security Training Platform

## 🎯 Overview

This repository contains **two separate applications** for learning SQL injection vulnerabilities:

1. **Secure Public Application** - Educational portal with safe SQL injection simulations
2. **Vulnerable Lab** - Docker-isolated application for hands-on practice

---

## 📋 Features

### Secure Public Application
- ✅ Secure authentication with Werkzeug password hashing
- ✅ CSRF protection with Flask-WTF
- ✅ Rate limiting with Flask-Limiter
- ✅ Parameterized queries (SQLAlchemy ORM)
- ✅ User progress tracking
- ✅ Interactive lessons and quizzes
- ✅ Safe SQL injection simulations (no real database queries)
- ✅ Professional educational UI

### Vulnerable Lab
- ✅ Intentionally vulnerable SQL injection examples
- ✅ Docker containerization with security hardening
- ✅ 5 educational exercises:
  - Authentication bypass
  - UNION-based injection
  - Error-based injection
  - Boolean-based blind SQLi
  - Time-based blind SQLi
- ✅ Localhost-only access (127.0.0.1)
- ✅ Non-root container user
- ✅ Read-only filesystem
- ✅ Isolated Docker network

---

## 🚀 Quick Start

### Secure Application

```bash
# Install dependencies
pip install -r requirements.txt

# Initialize database
python -m secure_app.init_db

# Run application
python app.py
```

**Access at:** http://127.0.0.1:5000

### Vulnerable Lab

```bash
# Navigate to vulnerable lab directory
cd vulnerable_lab

# Initialize database
python init_db.py

# Or run with Docker
docker-compose up
```

**Access at:** http://127.0.0.1:5001

---

## 📚 Educational Modules

### Secure Application Curriculum
1. SQL Injection Fundamentals
2. Authentication Bypass
3. Union-Based Injection
4. Blind SQL Injection
5. Advanced Injection Techniques
6. Secure Coding Practices

### Vulnerable Lab Exercises
1. `/login` - Authentication Bypass
2. `/union-demo` - UNION-based Injection
3. `/error-demo` - Error-Based Injection
4. `/blind-demo` - Boolean-Based Blind SQLi
5. `/time-demo` - Time-Based Blind SQLi

---

## 🔒 Security

### Secure Application
- Password hashing: PBKDF2-SHA256 (310,000 iterations)
- CSRF protection: Flask-WTF tokens
- Rate limiting: 200/day, 50/hour default
- Session security: HttpOnly, SameSite=Lax
- SQL injection prevention: SQLAlchemy ORM
- Input validation: Server-side validation

### Vulnerable Lab
- Localhost-only binding (127.0.0.1)
- Docker isolation (non-root, read-only, capabilities dropped)
- Intentionally vulnerable (for educational purposes only)
- Never expose to public networks

---

## 📂 Project Structure

```
Sqli-security/
├── app.py                          # Secure app entry point
├── requirements.txt                # Dependencies
├── secure_app/                     # Secure application
│   ├── __init__.py
│   ├── config.py
│   ├── models.py
│   ├── forms.py
│   ├── routes.py
│   ├── init_db.py
│   └── templates/
│       ├── base.html
│       ├── home.html
│       ├── about.html
│       ├── auth/
│       │   ├── login.html
│       │   └── register.html
│       └── dashboard/
│           ├── index.html
│           ├── module.html
│           ├── lesson.html
│           ├── quiz.html
│           └── simulation.html
├── vulnerable_lab/                 # Vulnerable application
│   ├── app.py
│   ├── init_db.py
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── templates/
│       ├── base.html
│       ├── index.html
│       └── vulnerable/
│           ├── login.html
│           ├── dashboard.html
│           ├── union_demo.html
│           ├── error_demo.html
│           ├── blind_demo.html
│           └── time_demo.html
├── tests/                          # Automated tests
│   ├── conftest.py
│   └── test_auth.py
├── ARCHITECTURE.md                 # Architecture diagrams
├── PROJECT_AUDIT.md                # Initial audit findings
├── SECURITY_MODEL.md               # Security architecture
├── SECURITY_REVIEW.md              # Security verification
├── LOCAL_LAB_GUIDE.md              # Vulnerable lab guide
├── DOCKER_SECURITY.md              # Docker hardening docs
├── DEPLOYMENT.md                   # Deployment instructions
├── TESTING.md                      # Testing documentation
├── PHASE2_REPORT.md                # Phase 2 implementation
├── PHASE3_REPORT.md                # Phase 3 implementation
├── PHASE4_REPORT.md                # Phase 4 verification
└── NOTES                           # Educational walkthroughs
```

---

## 🧪 Testing

### Run Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test
pytest tests/test_auth.py::test_password_hashing -v
```

### Test Coverage

- ✅ User registration
- ✅ User login
- ✅ Password hashing
- ✅ Session management
- ✅ CSRF protection
- ✅ Rate limiting
- ✅ Duplicate prevention

---

## 🛠️ Development

### Prerequisites

- Python 3.13+
- PostgreSQL (for secure app production)
- Docker (for vulnerable lab)

### Setup

```bash
# Clone repository
git clone https://github.com/mouzkhan/Sqli-security.git
cd Sqli-security

# Install dependencies
pip install -r requirements.txt

# Initialize secure app database
python -m secure_app.init_db

# Initialize vulnerable lab database
cd vulnerable_lab && python init_db.py
```

---

## 📖 Documentation

| Document | Description |
|----------|-------------|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Architecture diagrams and stack |
| [SECURITY_MODEL.md](SECURITY_MODEL.md) | Security boundaries |
| [SECURITY_REVIEW.md](SECURITY_REVIEW.md) | Security verification report |
| [LOCAL_LAB_GUIDE.md](LOCAL_LAB_GUIDE.md) | Vulnerable lab usage guide |
| [DOCKER_SECURITY.md](DOCKER_SECURITY.md) | Docker hardening details |
| [DEPLOYMENT.md](DEPLOYMENT.md) | Deployment instructions |
| [TESTING.md](TESTING.md) | Testing documentation |

---

## 🚫 Important Warnings

### Vulnerable Lab
> ⚠️ **WARNING**: This is a deliberately vulnerable application for educational purposes only.

- Never expose to public networks
- Only use on localhost (127.0.0.1)
- Do not use for unauthorized testing
- All data is fictional and educational

### Secure Application
> ✅ **This application is production-ready** with proper security controls.

- Safe SQL injection simulations only
- No real database queries executed
- Production security controls enabled
- Suitable for public deployment

---

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Write tests for new functionality
4. Submit a pull request

---

## 📄 License

MIT License - See [LICENSE](LICENSE) for details.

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

---

*End of README*
