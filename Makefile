.PHONY: help dev build stop logs clean

help:
	@echo "AI Project Manager - Available Commands"
	@echo "========================================"
	@echo "make dev        - Start development environment"
	@echo "make build      - Build docker images"
	@echo "make stop       - Stop all services"
	@echo "make logs       - View logs"
	@echo "make clean      - Clean everything"
	@echo "make health     - Check health status"

dev:
	docker-compose up -d
	@echo "✅ Started development environment"
	@echo "Frontend:  http://localhost:3000"
	@echo "Backend:   http://localhost:8000"
	@echo "API Docs:  http://localhost:8000/docs"

build:
	docker-compose build

stop:
	docker-compose down
	@echo "✅ Stopped all services"

logs:
	docker-compose logs -f

health:
	@echo "Checking services..."
	@curl -s http://localhost:8000/health && echo " ✅ Backend" || echo " ❌ Backend"
	@curl -s http://localhost:3000 > /dev/null && echo " ✅ Frontend" || echo " ❌ Frontend"
	@curl -s http://localhost:11434/api/tags > /dev/null && echo " ✅ Ollama" || echo " ❌ Ollama"

clean:
	docker-compose down -v
	@echo "✅ Cleaned everything"