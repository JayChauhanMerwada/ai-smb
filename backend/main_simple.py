# main_simple.py - Minimal FastAPI Backend (No Complex Dependencies)

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime

# FastAPI App
app = FastAPI(title="AI Project Manager API", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage (simple database replacement)
projects_db = {}
tasks_db = {}
users_db = {}

# ============== SCHEMAS ==============

class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None

class ProjectResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    created_at: datetime

class TaskCreate(BaseModel):
    project_id: str
    title: str
    description: Optional[str] = None
    priority: str = "medium"

class TaskResponse(BaseModel):
    id: str
    project_id: str
    title: str
    status: str
    priority: str
    created_at: datetime

class UserCreate(BaseModel):
    email: EmailStr
    name: str

class UserResponse(BaseModel):
    id: str
    email: str
    name: str

# ============== ENDPOINTS ==============

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "ok",
        "timestamp": datetime.utcnow(),
        "mode": "simple (no Docker)"
    }

# Projects
@app.post("/api/projects", response_model=ProjectResponse)
async def create_project(project: ProjectCreate):
    """Create a new project"""
    project_id = str(uuid.uuid4())
    projects_db[project_id] = {
        "id": project_id,
        "name": project.name,
        "description": project.description,
        "created_at": datetime.utcnow(),
        "status": "planning"
    }
    return projects_db[project_id]

@app.get("/api/projects", response_model=List[ProjectResponse])
async def list_projects():
    """List all projects"""
    return list(projects_db.values())

@app.get("/api/projects/{project_id}", response_model=ProjectResponse)
async def get_project(project_id: str):
    """Get project by ID"""
    if project_id not in projects_db:
        raise HTTPException(status_code=404, detail="Project not found")
    return projects_db[project_id]

# Tasks
@app.post("/api/tasks", response_model=TaskResponse)
async def create_task(task: TaskCreate):
    """Create a new task"""
    if task.project_id not in projects_db:
        raise HTTPException(status_code=404, detail="Project not found")
    
    task_id = str(uuid.uuid4())
    tasks_db[task_id] = {
        "id": task_id,
        "project_id": task.project_id,
        "title": task.title,
        "description": task.description,
        "status": "backlog",
        "priority": task.priority,
        "created_at": datetime.utcnow()
    }
    return tasks_db[task_id]

@app.get("/api/tasks", response_model=List[TaskResponse])
async def list_tasks(project_id: Optional[str] = None):
    """List tasks, optionally filtered by project"""
    tasks = list(tasks_db.values())
    if project_id:
        tasks = [t for t in tasks if t["project_id"] == project_id]
    return tasks

@app.get("/api/tasks/{task_id}", response_model=TaskResponse)
async def get_task(task_id: str):
    """Get task by ID"""
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail="Task not found")
    return tasks_db[task_id]

@app.put("/api/tasks/{task_id}")
async def update_task(task_id: str, updates: dict):
    """Update task"""
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail="Task not found")
    
    tasks_db[task_id].update(updates)
    return tasks_db[task_id]

# Users
@app.post("/api/users", response_model=UserResponse)
async def create_user(user: UserCreate):
    """Create a new user"""
    user_id = str(uuid.uuid4())
    users_db[user_id] = {
        "id": user_id,
        "email": user.email,
        "name": user.name
    }
    return users_db[user_id]

@app.get("/api/users", response_model=List[UserResponse])
async def list_users():
    """List all users"""
    return list(users_db.values())

# Stats
@app.get("/api/stats")
async def get_stats():
    """Get system statistics"""
    return {
        "projects_count": len(projects_db),
        "tasks_count": len(tasks_db),
        "users_count": len(users_db),
        "timestamp": datetime.utcnow()
    }

# AI Endpoints (Simplified - no actual ML)
@app.post("/api/agents/task-assignment")
async def assign_task():
    """Mock AI task assignment"""
    return {
        "status": "This endpoint would use AI to assign tasks",
        "note": "To enable real AI: pip install ollama langchain",
        "assigned_to": "user_" + str(uuid.uuid4())[:8]
    }

@app.post("/api/agents/forecast")
async def forecast():
    """Mock delay forecasting"""
    return {
        "status": "This endpoint would forecast delays",
        "risk": "low",
        "delay_days": 0
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)