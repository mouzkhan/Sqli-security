# Local Vulnerable Lab Guide

## Overview

This guide explains how to set up and use the **Vulnerable SQL Injection Lab** for educational purposes.

⚠️ **WARNING**: This is a deliberately vulnerable application. Do not expose it to public networks or use it for unauthorized testing.

---

## Quick Start

### Prerequisites
- Docker Desktop (or Docker Engine)
- Docker Compose v2+

### Starting the Lab

```bash
cd vulnerable_lab
docker-compose up --build
```

The lab will be accessible at: **http://127.0.0.1:5001**

### Stopping the Lab

```bash
docker-compose down
```

To also remove volumes (database):

```bash
docker-compose down -v
```

---

## Exercises Available

| Exercise | URL | Description |
|----------|-----|-------------|
| Authentication Bypass | `/login` | Learn auth bypass with SQL injection |
| UNION Injection | `/union-demo` | Extract data from other tables |
| Error-Based | `/error-demo` | Extract data from error messages |
| Blind SQLi | `/blind-demo` | Extract data via True/False responses |
| Time-Based | `/time-demo` | Extract data via time delays |

---

## Database Schema

### Users Table
| Column | Type | Example |
|--------|------|---------|
| id | INTEGER | 1 |
| username | TEXT | admin |
| password | TEXT | admin123 (plaintext - VULNERABLE) |
| role | TEXT | admin/user |

### Secrets Table
Contains hidden data to extract via UNION injection:
- `FLAG{Vulnerable_Lab_Demo}`
- `SECRET_KEY: sk_test_12345`
- `API_TOKEN: abc123xyz`

### Products Table
- Laptop, Mouse, Keyboard, Monitor, Headphones

### Orders Table
- Sample order data for error-based injection

---

## Security Hardening

The Docker container includes these security controls:

- ✅ Non-root user (`appuser`)
- ✅ Read-only root filesystem
- ✅ `no-new-privileges` enabled
- ✅ All Linux capabilities dropped
- ✅ Localhost-only port binding (127.0.0.1:5001)
- ✅ Isolated Docker network
- ✅ Resource limits (CPU/Memory)
- ✅ Temporary filesystem for `/tmp`

---

## Testing Vulnerabilities

### 1. Authentication Bypass

1. Navigate to http://127.0.0.1:5001/login
2. Enter username: `admin'--`
3. Enter anything as password
4. You'll be logged in as admin!

**Secure Solution:**
```python
# Vulnerable
query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"

# Secure
query = "SELECT * FROM users WHERE username = ? AND password = ?"
cursor.execute(query, (username, password))
```

### 2. UNION Injection

1. Navigate to http://127.0.0.1:5001/union-demo
2. Enter in search: `' UNION SELECT 1,2,3,secret_flag FROM secrets--`
3. The secrets table data appears in the results!

**Secure Solution:**
```python
# Use parameterized queries
query = "SELECT * FROM users WHERE username LIKE ?"
cursor.execute(query, (f'%{search}%',))
```

### 3. Error-Based Injection

1. Navigate to http://127.0.0.1:5001/error-demo
2. Enter ID: `1 AND 1=CONVERT(int,(SELECT table_name FROM information_schema.tables))`
3. Error message reveals table structure!

### 4. Blind SQL Injection

1. Navigate to http://127.0.0.1:5001/blind-demo
2. Enter: `admin' OR '1'='1`
3. Response: "User Exists (True)"

### 5. Time-Based Injection

1. Navigate to http://127.0.0.1:5001/time-demo
2. Observe response time
3. Time-based extraction shows delays

---

## Docker Troubleshooting

### Container won't start

```bash
# Check logs
docker-compose logs

# Rebuild
docker-compose up --build
```

### Port already in use

```bash
# Stop any existing container
docker-compose down

# Check what's using port 5001
netstat -ano | findstr :5001
```

### Database issues

```bash
# Remove database volume
docker-compose down -v

# Reinitialize
docker-compose up
```

---

## Security Recommendations

1. **Never expose to public networks**
   - Only use `127.0.0.1` binding
   - Don't publish ports to `0.0.0.0`

2. **Use in isolated environment**
   - Run on development machine only
   - Don't share with production networks

3. **Educational use only**
   - Do not test systems without authorization
   - Use only for learning SQL injection concepts

4. **Destroy after use**
   - Remove database and containers when done
   - Don't persist sensitive data

---

## Comparison: Secure vs Vulnerable

| Feature | Secure App | Vulnerable Lab |
|---------|------------|----------------|
| Password Storage | Hashed (PBKDF2) | Plaintext |
| SQL Queries | Parameterized | String concatenation |
| CSRF Protection | Enabled | Disabled |
| Rate Limiting | Enabled | Disabled |
| Input Validation | Server-side | None |
| Database | PostgreSQL/SQLite | SQLite (local only) |
| Access | Public (with auth) | Localhost only |

---

## Next Steps

1. Complete all exercises in the vulnerable lab
2. Compare with secure coding examples
3. Understand the security implications
4. Learn prevention techniques
5. Move to production deployment (Phase 4)

---

*End of Local Lab Guide*
