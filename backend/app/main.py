"""
Project Catalyst Backend
FastAPI application for medical device signal processing with AI compliance auditing.
"""

from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional
import hashlib
from datetime import datetime

from .agents.workflow import create_catalyst_workflow
from .models import AnalysisRequest, AnalysisResponse, ReflectionEntry

# Initialize FastAPI app
app = FastAPI(
    title="Project Catalyst API",
    description="Compliance-as-Code for Medical Device Signal Processing",
    version="0.1.0"
)

# CORS middleware for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory store for demo (replace with Redis/DB in production)
analysis_store: Dict[str, Dict] = {}


@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "project-catalyst-backend"
    }


@app.post("/api/analyze", response_model=Dict[str, str])
async def analyze_signal(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    """
    Upload CSV signal data and trigger async analysis with Reflection Loop.
    Returns a task_id for status polling.
    """
    # Generate task ID from file content hash
    content = await file.read()
    task_id = hashlib.sha256(content).hexdigest()[:16]
    
    # Save uploaded file
    file_path = f"backend/data/{task_id}_{file.filename}"
    with open(file_path, "wb") as f:
        f.write(content)
    
    # Initialize analysis status
    analysis_store[task_id] = {
        "status": "processing",
        "file_path": file_path,
        "progress": 0,
        "reflection_history": [],
        "result": None,
        "error": None
    }
    
    # Run analysis in background
    background_tasks.add_task(run_analysis, task_id, file_path)
    
    return {"task_id": task_id, "status": "processing"}


@app.get("/api/status/{task_id}")
async def get_analysis_status(task_id: str):
    """Poll analysis status and get reflection logs"""
    if task_id not in analysis_store:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return analysis_store[task_id]


async def run_analysis(task_id: str, file_path: str):
    """
    Background task that runs the LangGraph Reflection Loop.
    Updates analysis_store with progress.
    """
    try:
        # Create workflow
        workflow = create_catalyst_workflow()
        
        # Initial state
        initial_state = {
            "session_id": task_id,
            "file_path": file_path,
            "iteration_count": 0,
            "input_data_hash": task_id,
            "features": {},
            "compliance_risks": [],
            "reflection_history": [],
            "current_stage": "data_ingestion",
            "verification_status": "PENDING"
        }
        
        # Stream execution
        async for chunk in workflow.astream(initial_state):
            # Update reflection history
            if "reflection_history" in chunk:
                analysis_store[task_id]["reflection_history"] = chunk["reflection_history"]
            
            # Update progress based on stage
            stage_progress = {
                "data_ingestion": 20,
                "feature_extraction": 40,
                "compliance_audit": 60,
                "reflection_loop": 80,
                "reporting": 100
            }
            current_stage = chunk.get("current_stage", "data_ingestion")
            analysis_store[task_id]["progress"] = stage_progress.get(current_stage, 0)
            
        # Mark complete
        analysis_store[task_id]["status"] = "completed"
        analysis_store[task_id]["result"] = {
            "features": initial_state.get("features", {}),
            "compliance_risks": initial_state.get("compliance_risks", []),
            "verification_status": initial_state.get("verification_status")
        }
        
    except Exception as e:
        analysis_store[task_id]["status"] = "failed"
        analysis_store[task_id]["error"] = str(e)


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "service": "Project Catalyst",
        "version": "0.1.0",
        "docs": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
