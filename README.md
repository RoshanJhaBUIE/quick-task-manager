# Quick Task Manager

A full-stack task management application built with React frontend and FastAPI backend for technical interview demonstration.

## Features

### Backend (FastAPI)
- **RESTful API** with 7 endpoints for complete CRUD operations
- **In-memory storage** using Python dictionaries
- **Pydantic validation** for request/response models
- **CORS enabled** for frontend integration
- **Error handling** with proper HTTP status codes
- **Task sorting** by completion status and priority (High → Medium → Low)

### Frontend (React)
- **Modern UI** with gradient backgrounds and glassmorphism effects
- **Responsive design** that works on desktop and mobile
- **Real-time updates** with automatic refresh
- **Task management** with create, read, update, delete operations
- **Priority system** with visual indicators (🔴 High, 🟡 Medium, 🟢 Low)
- **Completion tracking** with progress statistics
- **Form validation** and error handling

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Health check |
| GET | `/api/tasks` | Get all tasks (sorted) |
| POST | `/api/tasks` | Create new task |
| GET | `/api/tasks/{id}` | Get single task |
| PUT | `/api/tasks/{id}` | Update task |
| DELETE | `/api/tasks/{id}` | Delete task |
| PATCH | `/api/tasks/{id}/toggle` | Toggle completion status |

## Task Structure

```json
{
  "id": "uuid-string",
  "title": "Task title",
  "description": "Optional description",
  "priority": "Low|Medium|High",
  "completed": false,
  "created_at": "ISO timestamp"
}
```

## Quick Start

### Local Development

#### Backend
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Production Deployment

#### Render.com Deployment
1. **Connect your GitHub repository** to Render
2. **Create a new Web Service** on Render
3. **Configure the service:**
   - **Build Command:** `./build.sh`
   - **Start Command:** `cd backend && gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:$PORT`
   - **Python Version:** 3.11.6
   - **Node Version:** 18
4. **Deploy!** Render will automatically build and deploy your app

#### Manual Deployment
```bash
# Build the frontend
cd frontend
npm run build

# Start the backend server
cd ../backend
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## Live Demo

🚀 **Live Application:** [https://quick-task-manager.onrender.com/](https://quick-task-manager.onrender.com/)

The app is successfully deployed on Render and fully functional!

## Demo Features

- ✅ **Professional UI** with modern design patterns
- ✅ **Complete CRUD operations** for task management
- ✅ **Priority-based sorting** and visual indicators
- ✅ **Progress tracking** with completion statistics
- ✅ **Error handling** and user feedback
- ✅ **Responsive design** for all screen sizes
- ✅ **Real-time updates** without page refresh
- ✅ **Live deployment** on Render.com

## Technical Highlights

- **FastAPI** with automatic API documentation at `/docs`
- **React hooks** for state management and side effects
- **Axios** for HTTP client with error handling
- **Pydantic models** for data validation
- **UUID generation** for unique task identifiers
- **CORS middleware** for cross-origin requests
- **Glassmorphism UI** with backdrop filters and gradients

Perfect for demonstrating full-stack development skills in a technical interview!
