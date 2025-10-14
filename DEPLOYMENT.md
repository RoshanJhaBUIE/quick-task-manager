# Render Deployment Guide

## Quick Fix for Status 127 Error

The "Exited with status 127" error means "command not found". Here are the solutions:

## Fix for Pydantic-Core Build Error

If you get a pydantic-core build error with Python 3.13, this is because pydantic-core 2.14.1 is incompatible with Python 3.13. The fix:

1. **Use Python 3.11.9** (specified in runtime.txt)
2. **Updated dependencies** to compatible versions
3. **Render should now use Python 3.11.9** instead of 3.13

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
- PYTHON_VERSION: 3.11.9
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
2. **Check Python version** - Should be 3.11.9 from runtime.txt
3. **Verify file paths** - All paths are relative to project root
4. **Check build logs** - Look for specific error messages
5. **Pydantic-core error** - Fixed by using Python 3.11.9 and updated dependencies

## Files Updated
- ✅ Fixed build.sh paths
- ✅ Updated render.yaml with inline commands
- ✅ Added root package.json for Node.js detection
- ✅ Simplified build process
- ✅ Updated Python version to 3.11.9
- ✅ Updated dependencies to compatible versions
