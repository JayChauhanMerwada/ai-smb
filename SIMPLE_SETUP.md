# SIMPLIFIED SETUP - No Docker (Local Development)

This approach runs everything directly on your machine without Docker complexity.

## What You Need

1. Python 3.11+ (already have n8n installed, so Python is there)
2. Node.js 20+ 
3. PostgreSQL (optional - we can use SQLite)
4. Redis (optional - we can use in-memory)

## Installation Steps

### Step 1: Create Virtual Environment

```bash
cd C:\Users\Chauh\ai-project-manager\backend
python -m venv venv
venv\Scripts\activate
```

### Step 2: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Start Backend

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be running at: http://localhost:8000

### Step 4: Frontend Setup (New Terminal)

```bash
cd C:\Users\Chauh\ai-project-manager\frontend
npm install
npm run dev
```

Frontend will be running at: http://localhost:3000

---

## That's It!

No Docker, no complex builds, just:
- ✅ Backend running on 8000
- ✅ Frontend running on 3000
- ✅ In-memory SQLite database
- ✅ In-memory Redis cache

---

## Alternative: Use Ollama Only (Optional)

If you want AI features:

```bash
# Download Ollama from https://ollama.ai
# Run it (handles AI inference locally)
ollama serve
```

Then your app will use local AI models without cloud APIs.

---

## Access Your App

- Dashboard: http://localhost:3000
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

---

## Stop Everything

Press Ctrl+C in each terminal.

---

This approach avoids all Docker complexity!