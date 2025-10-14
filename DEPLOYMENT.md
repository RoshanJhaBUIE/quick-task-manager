# Render Deployment Guide

## Quick Fix for Status 127 Error

The "Exited with status 127" error means "command not found". Here are the solutions:

### Option 1: Use render.yaml (Recommended)
The `render.yaml` file is now configured with inline build commands that should work reliably.

### Option 2: Manual Configuration
If you prefer manual setup on Render dashboard:

**Build Command:**
```bash
pip install -r backend/requirements.txt
npm install
npm run build
```

**Start Command:**
```bash
cd backend && gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:$PORT
```

**Environment Variables:**
- PYTHON_VERSION: 3.11.6
- NODE_VERSION: 18

### Option 3: Alternative Build Commands
If the above doesn't work, try these alternatives:

**Build Command:**
```bash
pip install -r backend/requirements.txt && cd frontend && npm install && npm run build
```

**Or:**
```bash
pip install -r backend/requirements.txt
cd frontend
npm install
npm run build
```

## Troubleshooting

1. **Make sure Node.js 18 is available** - Render should detect this from package.json
2. **Check Python version** - Should be 3.11.6 from runtime.txt
3. **Verify file paths** - All paths are relative to project root
4. **Check build logs** - Look for specific error messages

## Files Updated
- ✅ Fixed build.sh paths
- ✅ Updated render.yaml with inline commands
- ✅ Added root package.json for Node.js detection
- ✅ Simplified build process
