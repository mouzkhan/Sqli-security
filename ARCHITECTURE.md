# Architecture Diagrams

## Current Architecture (Vulnerable)

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER BROWSER                              │
└─────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Flask Application (app.py)                    │
│                                                                  │
│  Routes:                                                         │
│  • /login          → SQL: String concatenation (VULNERABLE)     │
│  • /dashboard      → SQL: String concatenation (VULNERABLE)     │
│  • /blind          → SQL: String concatenation (VULNERABLE)     │
│  • /time           → SQL: String concatenation (VULNERABLE)     │
│                                                                  │
│  Security:                                                       │
│  • Plaintext passwords                                           │
│  • No CSRF protection                                            │
│  • No rate limiting                                              │
│  • Debug mode enabled                                            │
└─────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────┐
│                   SQLite Database (sqli_lab.db)                  │
│                                                                  │
│  Tables:                                                         │
│  • users (id, username, password, role)                        │
│  • secrets (id, secret_flag)                                    │
│                                                                  │
│  Data:                                                           │
│  • Plaintext credentials                                         │
│  • Flag in secrets table                                         │
└─────────────────────────────────────────────────────────────────┘
```

---

## Target Architecture (Option C)

### Part A: Secure Public Application

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER BROWSER                              │
└─────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────┐
│              Secure Flask Application (secure_app/)             │
│                                                                  │
│  Routes:                                                         │
│  • /                → Landing page                              │
│  • /register        → User registration (secure)                │
│  • /login           → Authentication (hashed passwords)         │
│  • /dashboard       → Course dashboard                          │
│  • /module/:id      → Lesson modules                            │
│  • /quiz/:id        → Knowledge checks                          │
│  • /simulation      → Safe SQLi simulation (no real DB)         │
│                                                                  │
│  Security Controls:                                              │
│  • ✓ Werkzeug password hashing                                  │
│  • ✓ flask-wtf CSRF protection                                  │
│  • ✓ flask-limiter rate limiting                                │
│  • ✓ flask-login session management                             │
│  • ✓ Parameterized SQL queries (SQLAlchemy ORM)                │
│  • ✓ Input validation                                            │
│  • ✓ Output escaping                                             │
│  • ✓ Secure cookie flags                                         │
│  • ✓ Content Security Policy                                    │
│  • ✓ Rate limiting                                               │
└─────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────┐
│              Secure Database (PostgreSQL/MySQL)                 │
│                                                                  │
│  Tables:                                                         │
│  • users (id, username, password_hash, email, created_at)      │
│  • modules (id, title, description, order)                     │
│  • lessons (id, module_id, title, content, order)              │
│  • exercises (id, lesson_id, title, type)                      │
│  • quiz_questions (id, exercise_id, question, options)         │
│  • quiz_attempts (id, user_id, exercise_id, score, timestamp)  │
│  • progress (id, user_id, module_id, completed)                │
│                                                                  │
│  Data:                                                           │
│  • Hashed user passwords                                         │
│  • Educational content only                                      │
│  • Progress tracking data                                        │
└─────────────────────────────────────────────────────────────────┘
```

---

### Part B: Local Vulnerable Lab

```
┌─────────────────────────────────────────────────────────────────┐
│              USER BROWSER (localhost only)                       │
└─────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────┐
│              Docker Container (vulnerable_lab/)                 │
│                                                                  │
│  Network:                                                        │
│  • Bound to 127.0.0.1 only                                       │
│  • Isolated Docker network                                       │
│  • No external access                                            │
│                                                                  │
│  Security (intentionally weak):                                  │
│  • ✗ Plaintext password storage                                 │
│  • ✗ No CSRF protection                                         │
│  • ✗ No rate limiting                                           │
│  • ✗ String concatenation SQL                                   │
│                                                                  │
│  Routes:                                                         │
│  • /login           → SQL: String concatenation                 │
│  • /dashboard       → SQL: String concatenation                 │
│  • /blind           → SQL: String concatenation                 │
│  • /time            → SQL: String concatenation                 │
└─────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────┐
│        Docker Container Database (SQLite isolated)              │
│                                                                  │
│  Isolation:                                                      │
│  • Read-only filesystem (where possible)                        │
│  • Non-root user                                                 │
│  • No network access to other services                          │
│  • Temporary storage only                                        │
│                                                                  │
│  Tables:                                                         │
│  • users (id, username, password, role)                        │
│  • secrets (id, secret_flag)                                    │
└─────────────────────────────────────────────────────────────────┘
```

---

## Docker Compose Network Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                      Docker Network (sqli-lab-net)              │
└─────────────────────────────────────────────────────────────────┘
                                   │
         ┌─────────────────────────┼─────────────────────────┐
         ▼                         ▼                         ▼
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  VULNERABLE LAB  │     │  PROTECTED PROXY│     │  LOGGING        │
│  (localhost only)│     │  (optional)     │     │  (optional)     │
│  • Flask app     │     │  • Rate limit   │     │  • Access logs  │
│  • SQLite DB     │     │  • Auth check   │     │  • Security logs│
└─────────────────┘     �─────────────────┘     └─────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    LOCAL DEVELOPER MACHINE                       │
│                    (127.0.0.1:5001 only)                        │
└─────────────────────────────────────────────────────────────────┘
```

---

## Data Flow: Safe Simulation Mode

```
┌─────────────────────────────────────────────────────────────────┐
│                    USER INPUT                                    │
│    (e.g., "admin' OR '1'='1" for educational testing)          │
└─────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────┐
│              Input Validation Layer                             │
│                                                                  │
│  • Check input length                                           │
│  • Sanitize special characters                                  │
│  • Validate expected format                                     │
└─────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────┐
│           Simulation Engine (Rule-based)                        │
│                                                                  │
│  Patterns to Detect:                                             │
│  • UNION SELECT      → Show UNION exploitation guide            │
│  • OR '1'='1'        → Show auth bypass explanation             │
│  • SLEEP(5)          → Show time-based technique                │
│  • AND 1=1           → Show boolean-based technique             │
│                                                                  │
│  Output:                                                         │
│  • Educational explanation                                      │
│  • Secure code example                                          │
│  • Mitigation strategy                                          │
└─────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────┐
│              Safe Response (No Database Query)                  │
│                                                                  │
│  • Educational content only                                     │
│  • Code examples                                                │
│  • Security recommendations                                     │
└─────────────────────────────────────────────────────────────────┘
```

---

## Technology Stack Summary

### Secure Public Application
| Layer | Technology | Purpose |
|-------|------------|---------|
| Framework | Flask 3.1.0 | Web application |
| ORM | SQLAlchemy 2.0 | Database abstraction |
| Authentication | flask-login 0.6.3 | User sessions |
| Security | flask-wtf 1.2.2 | CSRF protection |
| Rate Limiting | flask-limiter 3.5.0 | Attack prevention |
| Password Hashing | Werkzeug 3.1.6 | Credential security |
| Testing | pytest 7.4.3 | Automated tests |
| Database | PostgreSQL/MySQL | Production database |

### Vulnerable Lab (Docker)
| Layer | Technology | Purpose |
|-------|------------|---------|
| Framework | Flask 3.1.0 | Web application |
| Database | SQLite 3 | Learning database |
| WSGI | Gunicorn 21.2.0 | Production server |
| Container | Docker 24.0+ | Isolation |
| Orchestration | Docker Compose 2.20+ | Multi-container |

---

*End of Architecture Diagrams*
