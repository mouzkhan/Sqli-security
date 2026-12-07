# Security Model

## Overview

This document describes the security architecture of the SQL Injection Training Platform.

## Two-Environment Architecture

### A. Secure Public Application

**Purpose:** Educational portal for learning SQL injection concepts

**Security Controls:**
- ✅ Werkzeug password hashing (PBKDF2-SHA256)
- ✅ Flask-WTF CSRF protection
- ✅ Flask-Limiter rate limiting (200/day, 50/hour default)
- ✅ Flask-Login session management
- ✅ SQLAlchemy ORM (parameterized queries)
- ✅ Input validation on all forms
- ✅ Output escaping via Jinja2
- ✅ Secure cookie flags (HTTPOnly, SameSite)
- ✅ Context processor injecting `current_user`

**No Vulnerable SQL Queries:**
- All database operations use parameterized queries via SQLAlchemy ORM
- User input never concatenated into SQL strings
- Input validated before any database operation

**Authentication Flow:**
1. User registers with validated username/email/password
2. Password hashed with PBKDF2-SHA256, 310000 iterations, 16-char salt
3. Login validates credentials against hash
4. Session created with secure cookies
5. Rate limiting prevents brute-force attacks

**Session Security:**
- Session cookie with `HttpOnly` flag
- `SameSite=Lax` for CSRF protection
- `PERMANENT_SESSION_LIFETIME=8 hours`
- Secure flags set in production

### B. Local Vulnerable Lab

**Purpose:** Hands-on SQL injection practice

**Isolation:**
- ✅ Bound to 127.0.0.1 only
- ✅ Separate Docker container
- ✅ Non-root user
- ✅ Read-only filesystem (where possible)
- ✅ Isolated Docker network
- ✅ Drops unnecessary capabilities
- ✅ No-new-privileges enabled
- ✅ Temporary storage only

**Security:**
- ❌ Intentionally vulnerable (for educational purposes)
- ❌ Plaintext password storage
- ❌ String concatenation SQL queries
- ❌ No CSRF protection
- ❌ No rate limiting
- ❌ Debug mode enabled

**Never exposed to public networks**

## Security Boundary

```
┌─────────────────────────────────────────────────────────────────┐
│                   PUBLIC NETWORK                                │
└─────────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│            SECURE PUBLIC APPLICATION                            │
│  • Parameterized queries ONLY                                  │
│  • Password hashing                                            │
│  • CSRF protection                                             │
│  • Rate limiting                                               │
│  • Input validation                                            │
└─────────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    SECURE DATABASE                              │
│  • Hashed passwords                                            │
│  • Educational content only                                    │
│  • No sensitive production data                                │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                  LOCAL DEVELOPER MACHINE                        │
└─────────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│          DOCKER CONTAINER (localhost only)                      │
│  • Isolated network namespace                                  │
│  • Non-root user                                               │
│  • Read-only filesystem                                        │
│  • No production data access                                   │
│  • Volatile storage                                            │
└─────────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│          VULNERABLE LAB DATABASE                                │
│  • Plaintext credentials (educational only)                    │
│  • Sample data only                                            │
│  • No sensitive information                                    │
└─────────────────────────────────────────────────────────────────┘
```

## Data Handling

### Public Application
- User passwords: ✅ Never stored in plaintext
- User data: ✅ Protected by authentication
- Session tokens: ✅ Secure, HTTPOnly, SameSite
- SQL queries: ✅ All parameterized
- Input: ✅ Validated and sanitized
- Output: ✅ Escaped via Jinja2

### Vulnerable Lab
- Passwords: ❌ Stored in plaintext (for demonstration)
- Data: ✅ Only fictional educational data
- Access: ✅ Localhost only, never public
- Documentation: ✅ Clear warnings about security implications

## Known Limitations

1. **Rate Limiting**
   - Default limits may need adjustment for high-traffic production
   - Consider Redis-backed storage for distributed deployments

2. **CSRF Protection**
   - Enabled by default
   - API endpoints should use token-based authentication

3. **Password Policy**
   - Minimum 8 characters (industry standard)
   - Consider adding complexity requirements for production

4. **Session Management**
   - 8-hour session lifetime
   - Consider shorter for sensitive applications

## Compliance Notes

This platform is designed for educational purposes and may not meet all compliance requirements for production systems. For production deployment:

1. Enable HTTPS with valid certificate
2. Set `SESSION_COOKIE_SECURE=True`
3. Configure proper rate limiting based on traffic
4. Implement proper logging and monitoring
5. Add additional authentication factors if needed
6. Conduct security audit before production use

## Reporting Security Issues

If you discover a security vulnerability in the public application:

1. **Do not** create a public issue
2. Email the maintainer directly with details
3. Allow reasonable time for response and fix
4. Report responsibly following responsible disclosure principles

---

*End of Security Model*
