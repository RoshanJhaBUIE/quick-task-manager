"""
FastAPI Backend for Quick Task Manager
A production-ready API for managing tasks with CRUD operations.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import Dict, List, Optional
from datetime import datetime
import uuid
import os

# Initialize FastAPI app
app = FastAPI(
    title="Quick Task Manager API",
    description="A comprehensive task management API with CRUD operations",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS for all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files from frontend build
frontend_dist_path = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist")
if os.path.exists(frontend_dist_path):
    app.mount("/static", StaticFiles(directory=frontend_dist_path), name="static")

# In-memory storage for tasks
tasks_db: Dict[str, Dict] = {}

# Pydantic models for request/response validation
class TaskCreate(BaseModel):
    """Request model for creating a task"""
    title: str = Field(..., min_length=1, max_length=200, description="Task title")
    description: Optional[str] = Field(None, max_length=1000, description="Task description")
    priority: str = Field("Low", description="Task priority: Low, Medium, or High")

class TaskUpdate(BaseModel):
    """Request model for updating a task"""
    title: Optional[str] = Field(None, min_length=1, max_length=200, description="Task title")
    description: Optional[str] = Field(None, max_length=1000, description="Task description")
    priority: Optional[str] = Field(None, description="Task priority: Low, Medium, or High")
    completed: Optional[bool] = Field(None, description="Task completion status")

class Task(BaseModel):
    """Response model for task data"""
    id: str = Field(..., description="Unique task identifier")
    title: str = Field(..., description="Task title")
    description: Optional[str] = Field(None, description="Task description")
    priority: str = Field(..., description="Task priority")
    completed: bool = Field(..., description="Task completion status")
    created_at: str = Field(..., description="Task creation timestamp")

class TaskListResponse(BaseModel):
    """Response model for task list"""
    tasks: List[Task] = Field(..., description="List of tasks")
    count: int = Field(..., description="Total number of tasks")

class HealthResponse(BaseModel):
    """Response model for health check endpoint"""
    status: str = Field(..., description="Service status")
    message: str = Field(..., description="Additional status information")

class MessageResponse(BaseModel):
    """Response model for simple messages"""
    message: str = Field(..., description="Response message")

def validate_priority(priority: str) -> bool:
    """Validate priority value"""
    return priority in ["Low", "Medium", "High"]

def get_priority_order(priority: str) -> int:
    """Get priority order for sorting (lower number = higher priority)"""
    priority_order = {"High": 1, "Medium": 2, "Low": 3}
    return priority_order.get(priority, 3)

def sort_tasks(tasks: List[Dict]) -> List[Dict]:
    """Sort tasks: incomplete first, then by priority High→Med→Low"""
    return sorted(tasks, key=lambda x: (x["completed"], get_priority_order(x["priority"])))

@app.get("/", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint to verify the service is running
    
    Returns:
        HealthResponse: Service status
    """
    return HealthResponse(
        status="Backend is running",
        message="Quick Task Manager API is ready"
    )

@app.get("/api/tasks", response_model=TaskListResponse)
async def get_tasks():
    """
    Get all tasks sorted by completion status and priority
    
    Returns:
        TaskListResponse: List of all tasks with count
    """
    tasks_list = list(tasks_db.values())
    sorted_tasks = sort_tasks(tasks_list)
    
    return TaskListResponse(
        tasks=[Task(**task) for task in sorted_tasks],
        count=len(tasks_list)
    )

@app.post("/api/tasks", response_model=Task)
async def create_task(task_data: TaskCreate):
    """
    Create a new task
    
    Args:
        task_data (TaskCreate): Task data to create
        
    Returns:
        Task: Created task
        
    Raises:
        HTTPException: If validation fails
    """
    # Validate priority
    if not validate_priority(task_data.priority):
        raise HTTPException(
            status_code=400,
            detail="Priority must be one of: Low, Medium, High"
        )
    
    # Generate unique ID and timestamp
    task_id = str(uuid.uuid4())
    created_at = datetime.now().isoformat()
    
    # Create task
    task = {
        "id": task_id,
        "title": task_data.title,
        "description": task_data.description,
        "priority": task_data.priority,
        "completed": False,
        "created_at": created_at
    }
    
    # Store in database
    tasks_db[task_id] = task
    
    return Task(**task)

@app.get("/api/tasks/{task_id}", response_model=Task)
async def get_task(task_id: str):
    """
    Get a single task by ID
    
    Args:
        task_id (str): Task ID
        
    Returns:
        Task: Task data
        
    Raises:
        HTTPException: If task not found
    """
    if task_id not in tasks_db:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )
    
    return Task(**tasks_db[task_id])

@app.put("/api/tasks/{task_id}", response_model=Task)
async def update_task(task_id: str, task_data: TaskUpdate):
    """
    Update a task (full update)
    
    Args:
        task_id (str): Task ID
        task_data (TaskUpdate): Updated task data
        
    Returns:
        Task: Updated task
        
    Raises:
        HTTPException: If task not found or validation fails
    """
    if task_id not in tasks_db:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )
    
    # Validate priority if provided
    if task_data.priority and not validate_priority(task_data.priority):
        raise HTTPException(
            status_code=400,
            detail="Priority must be one of: Low, Medium, High"
        )
    
    # Get existing task
    existing_task = tasks_db[task_id]
    
    # Update task with provided fields
    updated_task = {
        "id": task_id,
        "title": task_data.title if task_data.title is not None else existing_task["title"],
        "description": task_data.description if task_data.description is not None else existing_task["description"],
        "priority": task_data.priority if task_data.priority is not None else existing_task["priority"],
        "completed": task_data.completed if task_data.completed is not None else existing_task["completed"],
        "created_at": existing_task["created_at"]
    }
    
    # Store updated task
    tasks_db[task_id] = updated_task
    
    return Task(**updated_task)

@app.delete("/api/tasks/{task_id}", response_model=MessageResponse)
async def delete_task(task_id: str):
    """
    Delete a task
    
    Args:
        task_id (str): Task ID
        
    Returns:
        MessageResponse: Success message
        
    Raises:
        HTTPException: If task not found
    """
    if task_id not in tasks_db:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )
    
    # Delete task
    del tasks_db[task_id]
    
    return MessageResponse(message="Task deleted successfully")

@app.patch("/api/tasks/{task_id}/toggle", response_model=Task)
async def toggle_task(task_id: str):
    """
    Toggle task completion status
    
    Args:
        task_id (str): Task ID
        
    Returns:
        Task: Updated task
        
    Raises:
        HTTPException: If task not found
    """
    if task_id not in tasks_db:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )
    
    # Toggle completion status
    tasks_db[task_id]["completed"] = not tasks_db[task_id]["completed"]
    
    return Task(**tasks_db[task_id])

@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Custom 404 handler"""
    return {"detail": "Endpoint not found"}

@app.exception_handler(422)
async def validation_error_handler(request, exc):
    """Custom validation error handler"""
    return {"detail": "Invalid request data", "errors": exc.errors()}

# Catch-all route to serve frontend
@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):
    """Serve the frontend application for any non-API routes"""
    frontend_dist_path = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist")
    index_path = os.path.join(frontend_dist_path, "index.html")
    
    if os.path.exists(index_path):
        return FileResponse(index_path)
    else:
        return {"message": "Frontend not built. Please run 'npm run build' in the frontend directory."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app", 
        host="0.0.0.0", 
        port=8000, 
        reload=True,
        log_level="info"
    )