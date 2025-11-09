# AI Project Manager Platform

AI-powered project management platform for distributed teams.

## Quick Start

### Prerequisites
- Docker & Docker Compose installed
- Git
- 5GB free disk space

### Start Everything

```bash
docker-compose up -d
```

Visit:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Database**: localhost:5432 (user: aipm, pass: aipm_pass)

## Services

| Service | Port | URL |
|---------|------|-----|
| Frontend (Next.js) | 3000 | http://localhost:3000 |
| Backend (FastAPI) | 8000 | http://localhost:8000 |
| Ollama (AI Runtime) | 11434 | http://localhost:11434 |
| PostgreSQL | 5432 | localhost:5432 |
| Redis | 6379 | localhost:6379 |
| ChromaDB | 8001 | http://localhost:8001 |

## Commands

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f backend

# Stop services
docker-compose down

# Health check
curl http://localhost:8000/health
```

## Features

- ✅ AI Task Assignment Agent
- ✅ Delay Forecasting
- ✅ Meeting Summarization
- ✅ Workload Optimization
- ✅ Real-time Dashboard
- ✅ PostgreSQL + ChromaDB
- ✅ Local Ollama inference

## Architecture

```
Frontend (Next.js 14)
        ↓
    API Gateway (FastAPI)
        ↓
AI Agents (LangChain)
        ↓
Ollama Runtime (Local)
```

## Documentation

See `/docs` folder for detailed setup, API, and deployment guides.

## Support

- API Docs: http://localhost:8000/docs
- GitHub Issues: Report bugs
- Docker Compose: Local development

## License

MIT