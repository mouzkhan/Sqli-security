# Docker Security Configuration

## Overview

This document describes the security hardening applied to the Vulnerable SQL Injection Lab Docker container.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    DOCKER HOST                                  │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Docker Container                            │  │
│  │  ┌────────────────────────────────────────────────────┐  │  │
│  │  │  Flask Application (vulnerable)                    │  │  │
│  │  │  - Intentionally vulnerable SQL queries            │  │  │
│  │  │  - Plaintext password storage                      │  │  │
│  │  └────────────────────────────────────────────────────┘  │  │
│  │  ┌────────────────────────────────────────────────────┐  │  │
│  │  │  SQLite Database (vulnerable_lab.db)               │  │  │
│  │  │  - Fictional data only                             │  │  │
│  │  └────────────────────────────────────────────────────┘  │  │
│  │                                                             │  │
│  │  SECURITY HARDENING:                                       │  │
│  │  ✅ Non-root user (appuser)                               │  │  │
│  │  ✅ Read-only root filesystem                             │  │  │
│  │  ✅ no-new-privileges                                     │  │  │
│  │  ✅ Capabilities dropped                                  │  │  │
│  │  ✅ Isolated network                                      │  │  │
│  │  ✅ Localhost-only binding                                │  │  │
│  │  ✅ Resource limits                                       │  │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
│  NETWORK ISOLATION:                                           │
│  - Bound to 127.0.0.1 only                                    │
│  - Private Docker network (172.28.0.0/16)                     │
│  - No external access                                         │
└─────────────────────────────────────────────────────────────────┘
```

---

## Security Controls

### 1. Non-Root User

**Dockerfile:**
```dockerfile
RUN groupadd -r appgroup && useradd -r -g appgroup appuser
USER appuser
```

**Verification:**
```bash
docker exec sqli-lab-vulnerable whoami
# Output: appuser
```

### 2. Read-Only Filesystem

**docker-compose.yml:**
```yaml
read_only: true
tmpfs:
  - /tmp
```

**Benefits:**
- Prevents malware persistence
- Blocks file-based attacks
- Ensures container immutability

### 3. No New Privileges

**docker-compose.yml:**
```yaml
security_opt:
  - no-new-privileges:true
```

**Benefits:**
- Prevents privilege escalation
- Blocks setuid binaries
- Enforces least privilege

### 4. Dropped Capabilities

**docker-compose.yml:**
```yaml
cap_drop:
  - ALL
```

**Benefits:**
- Removes all Linux capabilities
- Blocks network manipulation
- Prevents system calls

### 5. Localhost-Only Binding

**docker-compose.yml:**
```yaml
ports:
  - "127.0.0.1:5001:5001"
```

**Benefits:**
- Not accessible from other machines
- No public exposure
- Network isolation

### 6. Isolated Network

**docker-compose.yml:**
```yaml
networks:
  sqli-lab-isolated:
    driver: bridge
    ipam:
      driver: default
      config:
        - subnet: 172.28.0.0/16
```

**Benefits:**
- Network segmentation
- No access to host network
- Isolated from other containers

### 7. Resource Limits

**docker-compose.yml:**
```yaml
deploy:
  resources:
    limits:
      cpus: '0.5'
      memory: 512M
```

**Benefits:**
- Prevents DoS attacks
- Resource isolation
- Cost control

---

## Verification Commands

### Check User

```bash
docker exec sqli-lab-vulnerable whoami
```

### Check Filesystem

```bash
docker exec sqli-lab-vulnerable ls -la /
# Should show read-only filesystem
```

### Check Network

```bash
# Check container IP
docker inspect sqli-lab-vulnerable | grep IPAddress

# Try to access from host
curl http://127.0.0.1:5001

# Try to access from other machine (should fail)
# This confirms localhost-only binding
```

### Check Running Processes

```bash
docker exec sqli-lab-vulnerable ps aux
# Should show appuser running processes
```

---

## What's NOT Protected

The following are intentionally NOT protected (for educational purposes):

| Feature | Status | Reason |
|---------|--------|--------|
| SQL Injection | Vulnerable | Educational demonstration |
| Plaintext Passwords | Vulnerable | Educational demonstration |
| CSRF | Disabled | Simplified testing |
| Rate Limiting | Disabled | Allows testing |
| Error Messages | Exposed | Shows database errors |

---

## Deployment Checklist

Before deploying the vulnerable lab, verify:

- [ ] Container only accessible via `127.0.0.1:5001`
- [ ] No exposed ports to `0.0.0.0`
- [ ] No network bridges to external networks
- [ ] Non-root user running application
- [ ] Read-only filesystem enabled
- [ ] Resource limits configured
- [ ] Documentation includes security warnings

---

## Comparison: Production vs Vulnerable Lab

| Security Control | Production | Vulnerable Lab |
|-----------------|------------|----------------|
| Non-root user | ✅ | ✅ |
| Read-only FS | ✅ | ✅ |
| Parameterized queries | ✅ | ❌ (intentional) |
| Password hashing | ✅ | ❌ (intentional) |
| CSRF protection | ✅ | ❌ (intentional) |
| Rate limiting | ✅ | ❌ (intentional) |
| Input validation | ✅ | ❌ (intentional) |
| Error handling | Generic | Detailed (for demo) |
| Localhost only | N/A | ✅ |

---

## Conclusion

The vulnerable lab is **hardened for local development only**. It includes:

- ✅ Container-level security (non-root, read-only, capabilities)
- ✅ Network isolation (localhost-only, private network)
- ✅ Resource protection (limits applied)

But **intentionally omits** application-level security to demonstrate vulnerabilities.

Never use this configuration in production or expose to public networks.

---

*End of Docker Security Documentation*
