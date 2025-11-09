#!/bin/bash
# Quick Health Check Script

echo "🔍 AI Project Manager - Health Check"
echo "===================================="
echo ""

# Check Docker
echo "1️⃣  Checking Docker..."
if docker --version > /dev/null 2>&1; then
    echo "   ✅ Docker installed"
else
    echo "   ❌ Docker not installed"
    exit 1
fi

# Check if services are running
echo ""
echo "2️⃣  Checking services..."

# Backend
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "   ✅ Backend (http://localhost:8000)"
else
    echo "   ❌ Backend not responding"
fi

# Frontend
if curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo "   ✅ Frontend (http://localhost:3000)"
else
    echo "   ❌ Frontend not responding"
fi

# Database
if psql -h localhost -U aipm -d ai_pm -c "\dt" > /dev/null 2>&1; then
    echo "   ✅ Database (localhost:5432)"
else
    echo "   ❌ Database not responding"
fi

# Ollama
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "   ✅ Ollama (http://localhost:11434)"
else
    echo "   ❌ Ollama not responding"
fi

echo ""
echo "3️⃣  Docker Compose Status:"
docker-compose ps

echo ""
echo "✅ Health check complete!"