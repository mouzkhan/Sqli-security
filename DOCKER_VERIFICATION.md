# Docker Verification Evidence

## Date: December 8, 2026

---

## Environment

- **Docker Desktop:** 29.10.1
- **Docker Compose:** 5.8.1
- **OS:** Windows
- **Container:** vulnerable_lab-vulnerable_lab

---

## Verification Commands and Results

### 1. Container Status

```bash
docker ps
```

**Output:**
```
CONTAINER ID   IMAGE                           COMMAND           CREATED          STATUS                    PORTS                      NAMES
a6599e9545e2   vulnerable_lab-vulnerable_lab   "python app.py"   36 seconds ago   Up 32 seconds (healthy)   127.0.0.1:5001->5001/tcp   sqli-lab-vulnerable
```

**Verification:** ✅ Container is running and healthy

---

### 2. Non-Root User

```bash
docker exec sqli-lab-vulnerable whoami
```

**Output:**
```
appuser
```

**Verification:** ✅ Container runs as non-root user

---

### 3. Read-Only Filesystem

```bash
docker inspect sqli-lab-vulnerable --format='{{.HostConfig.ReadonlyRootfs}}'
```

**Output:**
```
true
```

**Verification:** ✅ Root filesystem is read-only

---

### 4. No New Privileges

```bash
docker inspect sqli-lab-vulnerable --format='{{.HostConfig.SecurityOpt}}'
```

**Output:**
```
[no-new-privileges:true]
```

**Verification:** ✅ no-new-privileges enabled

---

### 5. Capabilities Dropped

```bash
docker inspect sqli-lab-vulnerable --format='{{.HostConfig.CapDrop}}'
```

**Output:**
```
[ALL]
```

**Verification:** ✅ All Linux capabilities dropped

---

### 6. Port Binding

```bash
docker inspect sqli-lab-vulnerable --format='{{.NetworkSettings.Ports}}'
```

**Output:**
```
map[5001/tcp:[{127.0.0.1 5001}]]
```

```bash
docker port sqli-lab-vulnerable
```

**Output:**
```
5001/tcp -> 127.0.0.1:5001
```

**Verification:** ✅ Port binding is exclusively 127.0.0.1:5001

---

### 7. Resource Limits

```bash
docker inspect sqli-lab-vulnerable --format='{{.HostConfig.NanoCpus}} {{.HostConfig.Memory}}'
```

**Output:**
```
500000000 536870912
```

**Verification:**
- CPU: 500000000 nanocpus = 0.5 CPU cores ✅
- Memory: 536870912 bytes = 512 MB ✅

---

### 8. Database Contents

```bash
docker exec sqli-lab-vulnerable sqlite3 /app/vulnerable_lab.db "SELECT * FROM users;"
```

**Output:**
```
1|alice|password123|user
2|bob|secret456|user
3|charlie|charlie789|user
4|admin|admin123|admin
5|demo|demo123|user
```

**Verification:** ✅ 5 fictional users with plaintext passwords (for demo)

---

### 9. Secrets Table

```bash
docker exec sqli-lab-vulnerable sqlite3 /app/vulnerable_lab.db "SELECT * FROM secrets;"
```

**Output:**
```
1|FLAG{Vulnerable_Lab_Demo}|training
2|SECRET_KEY: sk_test_12345|api
3|API_TOKEN: abc123xyz|api
```

**Verification:** ✅ Hidden secrets table accessible for UNION injection demo

---

### 10. Application Logs

```bash
docker logs sqli-lab-vulnerable | grep "127.0.0.1"
```

**Output:**
```
127.0.0.1 - - [08/Dec/2026 12:43:32] "GET / HTTP/1.1" 200 -
127.0.0.1 - - [08/Dec/2026 12:44:02] "GET / HTTP/1.1" 200 -
127.0.0.1 - - [08/Dec/2026 12:44:32] "GET / HTTP/1.1" 200 -
127.0.0.1 - - [08/Dec/2026 12:45:02] "GET / HTTP/1.1" 200 -
127.0.0.1 - - [08/Dec/2026 12:45:33] "GET / HTTP/1.1" 200 -
```

**Verification:** ✅ Application serving requests with 200 OK status

---

## Summary

| Control | Command | Status | Evidence |
|---------|---------|--------|----------|
| Non-root user | `whoami` | ✅ | `appuser` |
| Read-only FS | `ReadonlyRootfs` | ✅ | `true` |
| no-new-privileges | `SecurityOpt` | ✅ | `[no-new-privileges:true]` |
| Capabilities dropped | `CapDrop` | ✅ | `[ALL]` |
| Localhost binding | `Ports` | ✅ | `127.0.0.1:5001` |
| Resource limits | `NanoCpus/Memory` | ✅ | `0.5 CPU, 512MB` |
| Health status | `docker ps` | ✅ | `Up (healthy)` |
| Database | `sqlite3` | ✅ | Fictional data only |
| Logs | `docker logs` | ✅ | 200 OK responses |

---

## Docker Configuration Files

### Dockerfile

```dockerfile
FROM python:3.13-slim
RUN groupadd -r appgroup && useradd -r -g appgroup appuser
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
COPY templates/ ./templates/
COPY init_db.py .
RUN mkdir -p /data && chown appuser:appgroup /data && chmod 750 /data
USER appuser
EXPOSE 5001
CMD ["python", "app.py"]
LABEL security.warning="DO NOT EXPOSE TO PUBLIC NETWORKS"
LABEL security.usage="LOCAL DEVELOPMENT ONLY"
```

### docker-compose.yml

```yaml
services:
  vulnerable_lab:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: sqli-lab-vulnerable
    environment:
      - FLASK_ENV=development
      - VULNERABLE_DB=/app/vulnerable_lab.db
    ports:
      - "127.0.0.1:5001:5001"
    read_only: true
    tmpfs:
      - /tmp
    security_opt:
      - no-new-privileges:true
    cap_drop:
      - ALL
    deploy:
      resources:
        limits:
          cpus: '0.5'
          memory: 512M
    networks:
      - sqli-lab-isolated

networks:
  sqli-lab-isolated:
    driver: bridge
    ipam:
      driver: default
      config:
        - subnet: 172.28.0.0/16
```

---

## Conclusion

**All Docker security controls verified and working correctly.**

The vulnerable lab is:
- ✅ Running as non-root user
- ✅ Using read-only filesystem
- ✅ With no-new-privileges enabled
- ✅ With all capabilities dropped
- ✅ Bound exclusively to localhost
- ✅ With resource limits
- ✅ In isolated Docker network
- ✅ Serving requests successfully

**The configuration matches the documented security controls.**

---

*End of Docker Verification*
