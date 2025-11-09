# TROUBLESHOOTING GUIDE

## Issue: npm ci failed / package-lock.json error

**FIXED!** Updated Dockerfile to use `npm install` instead of `npm ci`

Solution:
```bash
cd C:\Users\Chauh\ai-project-manager
docker-compose down
docker system prune -f
.\setup.bat
```

---

## Issue: Port already in use

Find and kill the process:
```bash
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

Or change port in docker-compose.yml:
```yaml
ports:
  - "8001:8000"  # Change 8000 to 8001
```

---

## Issue: Docker won't start

1. Restart Docker Desktop manually
2. Try again:
```bash
docker-compose down
docker-compose up -d
```

---

## Issue: Still getting build errors

Complete reset:
```bash
# Stop and remove everything
docker-compose down -v

# Clean Docker system
docker system prune -af

# Rebuild fresh
docker-compose build --no-cache

# Start
docker-compose up -d
```

---

## Issue: Services won't stay running

Check logs:
```bash
docker-compose logs backend
docker-compose logs frontend
docker-compose logs db
```

---

## Quick Health Check

```bash
# All services status
docker-compose ps

# Backend health
curl http://localhost:8000/health

# Check logs
docker-compose logs -f
```

---

## Success Indicators

✅ `docker-compose ps` shows all services UP  
✅ http://localhost:3000 loads  
✅ http://localhost:8000/docs shows Swagger UI  
✅ `curl http://localhost:8000/health` returns 200