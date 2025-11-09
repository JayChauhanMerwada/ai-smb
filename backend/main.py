# main.py - FastAPI Backend for AI Project Manager

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from sqlalchemy import create_engine, Column, String, DateTime, UUID, Boolean, Integer, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from typing import List, Optional
import uuid
from datetime import datetime, timedelta
import os
import asyncio

# Environment
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:pass@localhost/ai_pm")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-prod")

# FastAPI App
app = FastAPI(title="AI Project Manager API", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://*.vercel.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ============== DATABASE MODELS ==============

class User(Base):
    __tablename__ = "users"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, index=True)
    name = Column(String)
    password_hash = Column(String)
    avatar_url = Column(String, nullable=True)
    role = Column(String, default="member")
    team_id = Column(PG_UUID(as_uuid=True), nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Team(Base):
    __tablename__ = "teams"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String)
    owner_id = Column(PG_UUID(as_uuid=True))
    workspace_id = Column(String, unique=True)
    settings = Column(JSON, default={})
    created_at = Column(DateTime, default=datetime.utcnow)

class Project(Base):
    __tablename__ = "projects"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    team_id = Column(PG_UUID(as_uuid=True))
    name = Column(String)
    description = Column(Text, nullable=True)
    status = Column(String, default="planning")
    deadline = Column(DateTime, nullable=True)
    budget_usd = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Task(Base):
    __tablename__ = "tasks"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(PG_UUID(as_uuid=True))
    title = Column(String)
    description = Column(Text, nullable=True)
    assigned_to = Column(PG_UUID(as_uuid=True), nullable=True)
    status = Column(String, default="backlog")
    priority = Column(String, default="medium")
    estimated_hours = Column(Integer, nullable=True)
    actual_hours = Column(Integer, nullable=True)
    due_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)

class Meeting(Base):
    __tablename__ = "meetings"
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(PG_UUID(as_uuid=True))
    title = Column(String)
    transcript = Column(Text, nullable=True)
    ai_summary = Column(JSON, nullable=True)
    action_items = Column(JSON, default=[])
    created_at = Column(DateTime, default=datetime.utcnow)
# ============== PYDANTIC SCHEMAS ==============

class UserCreate(BaseModel):
    email: EmailStr
    name: str
    password: str

class UserResponse(BaseModel):
    id: uuid.UUID
    email: str
    name: str
    role: str
    created_at: datetime
    class Config:
        from_attributes = True

class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None
    deadline: Optional[datetime] = None
    budget_usd: Optional[int] = None

class ProjectResponse(BaseModel):
    id: uuid.UUID
    team_id: uuid.UUID
    name: str
    status: str
    deadline: Optional[datetime]
    class Config:
        from_attributes = True

class TaskCreate(BaseModel):
    project_id: uuid.UUID
    title: str
    description: Optional[str] = None
    priority: str = "medium"
    estimated_hours: Optional[int] = None
    due_date: Optional[datetime] = None

class TaskResponse(BaseModel):
    id: uuid.UUID
    project_id: uuid.UUID
    title: str
    status: str
    assigned_to: Optional[uuid.UUID]
    priority: str
    class Config:
        from_attributes = True

class TaskAssignmentRequest(BaseModel):
    task_id: uuid.UUID
    project_id: uuid.UUID

class SmartAssignmentResponse(BaseModel):
    task_id: uuid.UUID
    assigned_to: uuid.UUID
    confidence: float
    reasoning: str
# ============== AI AGENTS ==============

try:
    from langchain_community.llms import Ollama
except ImportError:
    from langchain.llms import Ollama
from langchain.prompts import PromptTemplate

def get_ollama_llm():
    """Initialize Ollama LLM connection"""
    return Ollama(base_url=OLLAMA_URL, model="llama2")

async def smart_task_assignment(
    task: Task,
    team_members: List[User],
    db: Session
) -> SmartAssignmentResponse:
    """AI Agent: Assign task to best team member"""
    
    llm = get_ollama_llm()
    
    team_info = "\n".join([
        f"- {m.name}: Skills={m.name}, Status=available"
        for m in team_members
    ])
    
    prompt = PromptTemplate(
        input_variables=["task_title", "task_desc", "team_info"],
        template="""Given this task and team members, assign the best person:

Task: {task_title}
Description: {task_desc}

Available Team Members:
{team_info}

Respond in JSON:
{{"best_person": "name", "confidence": 0.95, "reasoning": "why"}}"""
    )
    
    result = await asyncio.to_thread(
        lambda: llm(prompt.format(
            task_title=task.title,
            task_desc=task.description or "",
            team_info=team_info
        ))
    )
    
    import json
    import re
    
    # Try to parse JSON, handling potential markdown code blocks
    try:
        # Remove markdown code blocks if present
        json_match = re.search(r'\{.*\}', result, re.DOTALL)
        if json_match:
            data = json.loads(json_match.group())
        else:
            data = json.loads(result)
    except json.JSONDecodeError:
        # Fallback if JSON parsing fails
        data = {
            "best_person": team_members[0].name if team_members else "Unknown",
            "confidence": 0.5,
            "reasoning": "Failed to parse AI response, using first team member"
        }
    
    # Find matching member
    if not team_members:
        raise HTTPException(status_code=400, detail="No team members found")
    
    assigned_member = next(
        (m for m in team_members if m.name == data.get("best_person", "")),
        team_members[0]
    )
    
    return SmartAssignmentResponse(
        task_id=task.id,
        assigned_to=assigned_member.id,
        confidence=data.get("confidence", 0.8),
        reasoning=data.get("reasoning", "")
    )

async def forecast_delay(
    project_id: uuid.UUID,
    db: Session
) -> dict:
    """AI Agent: Predict 7-14 day delays"""
    
    llm = get_ollama_llm()
    tasks = db.query(Task).filter(Task.project_id == project_id).all()
    
    incomplete_tasks = [t for t in tasks if t.status != "done"]
    total_hours = sum(t.estimated_hours or 0 for t in incomplete_tasks)
    
    prompt = PromptTemplate(
        input_variables=["total_hours", "task_count"],
        template="""Analyze project risk:
- Total remaining hours: {total_hours}
- Tasks pending: {task_count}

Predict delay risk (high/medium/low) and recommend action.
Respond in JSON: {{"risk": "high", "delay_days": 5, "action": "..."}}"""
    )
    
    result = await asyncio.to_thread(
        lambda: llm(prompt.format(total_hours=total_hours, task_count=len(incomplete_tasks)))
    )
    
    import json
    import re
    
    try:
        # Remove markdown code blocks if present
        json_match = re.search(r'\{.*\}', result, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
        else:
            return json.loads(result)
    except json.JSONDecodeError:
        # Fallback response if JSON parsing fails
        return {
            "risk": "medium",
            "delay_days": 7,
            "action": "Review project timeline and allocate additional resources"
        }

async def summarize_meeting(transcript: str) -> dict:
    """AI Agent: Summarize meeting transcript"""
    
    llm = get_ollama_llm()
    
    prompt = PromptTemplate(
        input_variables=["transcript"],
        template="""Summarize this meeting:
{transcript}

Extract in JSON: {{"summary": "...", "action_items": ["item1", "item2"], "key_decisions": ["..."]}}"""
    )
    
    result = await asyncio.to_thread(
        lambda: llm(prompt.format(transcript=transcript))
    )
    
    import json
    import re
    
    try:
        # Remove markdown code blocks if present
        json_match = re.search(r'\{.*\}', result, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
        else:
            return json.loads(result)
    except json.JSONDecodeError:
        # Fallback response if JSON parsing fails
        return {
            "summary": "Meeting summary could not be generated automatically.",
            "action_items": [],
            "key_decisions": []
        }
# ============== ENDPOINTS ==============

@app.get("/health")
async def health():
    return {"status": "ok", "timestamp": datetime.utcnow()}

# Project Endpoints
@app.post("/api/projects", response_model=ProjectResponse)
async def create_project(
    project: ProjectCreate,
    team_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    db_project = Project(
        id=uuid.uuid4(),
        team_id=team_id,
        name=project.name,
        description=project.description,
        deadline=project.deadline,
        budget_usd=project.budget_usd
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

@app.get("/api/projects/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

# Task Endpoints
@app.post("/api/tasks", response_model=TaskResponse)
async def create_task(
    task: TaskCreate,
    db: Session = Depends(get_db)
):
    # Verify project exists
    project = db.query(Project).filter(Project.id == task.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    db_task = Task(
        id=uuid.uuid4(),
        project_id=task.project_id,
        title=task.title,
        description=task.description,
        priority=task.priority,
        estimated_hours=task.estimated_hours,
        due_date=task.due_date,
        updated_at=datetime.utcnow()
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

@app.get("/api/tasks/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
# AI: Smart Task Assignment
@app.post("/api/agents/task-assignment", response_model=SmartAssignmentResponse)
async def assign_task_smart(
    request: TaskAssignmentRequest,
    db: Session = Depends(get_db)
):
    task = db.query(Task).filter(Task.id == request.task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    project = db.query(Project).filter(Project.id == request.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Verify task belongs to project
    if task.project_id != project.id:
        raise HTTPException(status_code=400, detail="Task does not belong to the specified project")
    
    # Get team members - users that belong to the project's team
    team_members = db.query(User).filter(User.team_id == project.team_id).all()
    if not team_members:
        raise HTTPException(status_code=400, detail="No team members found for this project's team")
    
    assignment = await smart_task_assignment(task, team_members, db)
    
    # Update task
    task.assigned_to = assignment.assigned_to
    task.status = "todo"
    task.updated_at = datetime.utcnow()
    db.commit()
    
    return assignment

# AI: Delay Forecast
@app.post("/api/agents/forecast")
async def forecast_project_delay(
    project_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    result = await forecast_delay(project_id, db)
    return result

# AI: Meeting Summary
@app.post("/api/agents/meeting-summary")
async def summarize_meeting_endpoint(
    meeting_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting or not meeting.transcript:
        raise HTTPException(status_code=400, detail="No transcript found")
    
    summary = await summarize_meeting(meeting.transcript)
    
    # Save summary
    meeting.ai_summary = summary
    meeting.action_items = summary.get("action_items", [])
    db.commit()
    
    return summary

# ============== STARTUP ==============

@app.on_event("startup")
async def startup():
    Base.metadata.create_all(bind=engine)
    print("✅ Database initialized")
    print("✅ Connecting to Ollama at", OLLAMA_URL)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)