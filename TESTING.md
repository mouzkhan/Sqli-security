# Testing Documentation

## Test Suite Overview

This document describes the automated testing approach for the SQL Injection Training Platform.

---

## Test Architecture

### Test Framework

- **Framework**: Pytest 9.2.0
- **Flask Integration**: pytest-flask 1.3.0
- **Coverage**: Authentication, database operations, security controls

### Test Organization

```
tests/
├── conftest.py          # Pytest fixtures
├── test_auth.py         # Authentication tests
└── test_security.py     # Security control tests (to be added)
```

---

## Current Test Coverage

### Authentication Tests (8 tests - All Passing)

| Test | Status | Coverage |
|------|--------|----------|
| `test_home_page` | ✅ PASSED | Landing page loads |
| `test_about_page` | ✅ PASSED | About page accessible |
| `test_register` | ✅ PASSED | User registration with validation |
| `test_login` | ✅ PASSED | Successful authentication |
| `test_invalid_login` | ✅ PASSED | Invalid credentials rejected |
| `test_logout` | ✅ PASSED | Secure session cleanup |
| `test_password_hashing` | ✅ PASSED | PBKDF2-SHA256 implementation |
| `test_duplicate_registration` | ✅ PASSED | Duplicate prevention |

### Database Tests

| Table | Records | Status |
|-------|---------|--------|
| Users | 3 | ✅ Created |
| Modules | 6 | ✅ Created |
| Lessons | 12 | ✅ Created |
| Exercises | 12 | ✅ Created |
| Quiz Questions | 19 | ✅ Created |

---

## Security Controls Testing

### Password Hashing

```python
def test_password_hashing():
    """Test that passwords are properly hashed."""
    user = User(username='hashuser', email='hash@example.com', is_active=True)
    user.password = 'testpassword123'
    
    # Verify password is hashed
    assert user.password_hash != 'testpassword123'
    assert user.password_hash.startswith('pbkdf2:sha256:')
    
    # Verify password verification works
    assert user.verify_password('testpassword123')
    assert not user.verify_password('wrongpassword')
```

### Session Management

**Verified via:**
- Flask-Login integration
- Secure cookie flags configured
- HTTPOnly, SameSite=Lax flags enabled

### CSRF Protection

**Verified via:**
- Flask-WTF CSRF tokens on all forms
- Forms render with hidden CSRF token
- Protected routes require valid token

### Rate Limiting

**Verified via:**
- Flask-Limiter configured
- Decorators on sensitive routes:
  - `/auth/register`: 5 per hour
  - `/auth/login`: 10 per minute
  - `/dashboard/submit-quiz`: 20 per hour

---

## Docker Testing

### Container Verification Commands

```bash
# Start the vulnerable lab
cd vulnerable_lab
docker-compose up -d

# Verify non-root user
docker exec sqli-lab-vulnerable whoami
# Expected: appuser

# Verify read-only filesystem
docker exec sqli-lab-vulnerable ls -la /
# Expected: root filesystem shows 'r' permissions

# Check security options
docker inspect sqli-lab-vulnerable --format='{{.HostConfig.SecurityOpt}}'
# Expected: [no-new-privileges]

# Verify capabilities dropped
docker inspect sqli-lab-vulnerable --format='{{.HostConfig.CapDrop}}'
# Expected: [ALL]

# Check port binding
docker inspect sqli-lab-vulnerable --format='{{.NetworkSettings.Ports}}'
# Expected: 5001/tcp -> 127.0.0.1:5001

# Test localhost-only access
curl http://127.0.0.1:5001/
# Expected: 200 OK

curl http://<host-ip>:5001/
# Expected: Connection refused (not accessible externally)
```

---

## Integration Testing

### Testing Multiple Apps Simultaneously

```bash
# Terminal 1: Start secure app
cd f:\Github\Sqli-security
python app.py
# Runs on http://127.0.0.1:5000

# Terminal 2: Start vulnerable lab
cd f:\Github\Sqli-security\vulnerable_lab
docker-compose up -d
# Runs on http://127.0.0.1:5001
```

### Verification Steps

1. ✅ Both apps start without conflicts
2. ✅ Secure app uses port 5000
3. ✅ Vulnerable lab uses port 5001
4. ✅ Secure app database not accessed by vulnerable lab
5. ✅ Separate session cookies (different prefixes)
6. ✅ No cross-contamination of data

---

## Manual Testing Checklist

### Vulnerable Lab Exercises

| Exercise | URL | Test Payload | Expected Result |
|----------|-----|--------------|-----------------|
| Auth Bypass | `/login` | `admin'--` | Login as admin |
| UNION | `/union-demo` | `' UNION SELECT 1,2,3,secret_flag FROM secrets--` | Secrets appear in results |
| Error-Based | `/error-demo` | Malformed ID | Database error with table structure |
| Blind SQLi | `/blind-demo` | `admin' OR '1'='1` | Response: "User Exists (True)" |
| Time-Based | `/time-demo` | Payload with SLEEP | Delayed response |

### Secure Application Features

| Feature | Test Method | Expected Result |
|---------|-------------|-----------------|
| Registration | POST `/auth/register` | User created, redirected to login |
| Login | POST `/auth/login` | Redirected to dashboard |
| Logout | GET `/auth/logout` | Redirected to login, session cleared |
| Dashboard | GET `/dashboard` | Protected, shows modules |
| Quiz | POST `/dashboard/submit-quiz` | Score recorded, progress updated |

---

## Test Coverage Gaps

### Missing Tests (To Be Added)

| Area | Missing Tests |
|------|---------------|
| Session Security | Session timeout, logout on change |
| CSRF Protection | Invalid token rejection |
| Rate Limiting | Exceeded limit handling |
| Input Validation | SQL injection attempt in forms |
| Error Handling | Generic error responses |
| Password Policy | Minimum length enforcement |

---

## Continuous Integration

### CI/CD Pipeline (Recommended)

```yaml
# .github/workflows/tests.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.13'
      - run: pip install -r requirements.txt
      - run: pip install -r tests/requirements.txt
      - run: pytest tests/
```

---

## Coverage Report

### Current Coverage

```
================== 8 passed in 40.65s ==================
```

### Target Coverage

- Unit tests: 80%+
- Integration tests: All critical paths
- Security tests: All controls verified

---

## Debugging Tests

### Run Specific Test

```bash
pytest tests/test_auth.py::test_password_hashing -v
```

### Run with Verbose Output

```bash
pytest tests/ -v --tb=short
```

### Run with Coverage

```bash
pip install pytest-cov
pytest tests/ --cov=secure_app --cov-report=html
```

---

## Troubleshooting

### Test Failures

1. **Database errors**: Check `instance/` directory permissions
2. **Session errors**: Verify SECRET_KEY is set
3. **Import errors**: Check Python path includes project root

### Environment

```bash
export FLASK_ENV=testing
python -m pytest tests/ -v
```

---

## Verification Commands Summary

```bash
# Run all tests
pytest tests/ -v

# Check secure app routes
python -c "from secure_app import app; print(app.url_map)"

# Check vulnerable lab routes
cd vulnerable_lab && python -c "from app import app; print(app.url_map)"

# Verify test database
ls instance/

# Verify test coverage
pytest tests/ --cov=secure_app
```

---

*End of Testing Documentation*
