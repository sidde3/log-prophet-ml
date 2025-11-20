# 🚀 Start the Flask API Server

## Quick Start

```bash
# Navigate to project directory
cd /Users/sidde/PythonProjects/predective-models

# Activate virtual environment  
source venv/bin/activate

# Start the server
python app.py
```

The server will start at: **http://localhost:8080**

## Why Port 8080?

Port 5000 is used by macOS AirPlay Receiver by default. The app uses port 8080 to avoid conflicts.

## Test the API

### Option 1: Web Browser
Open: http://localhost:8080

### Option 2: Health Check
```bash
curl http://localhost:8080/health
```

### Option 3: Make a Prediction
```bash
curl -X POST http://localhost:8080/predict \
  -H "Content-Type: application/json" \
  -d '{
    "server_id": "server_010",
    "response_time_ms": 450,
    "cpu_usage": 92,
    "memory_usage": 87,
    "request_count": 60,
    "error_count": 8,
    "status_code": 500,
    "log_level": "CRITICAL"
  }'
```

### Option 4: Run Test Suite
```bash
python test_api.py
```

## Stop the Server

Press `Ctrl+C` in the terminal where the server is running.

Or find and kill the process:
```bash
ps aux | grep "python app.py"
kill <PID>
```

## Troubleshooting

### "ModuleNotFoundError: No module named 'flask'"
Make sure you activated the venv and Flask is installed for Python 3.13:
```bash
source venv/bin/activate
python -m pip install Flask==3.0.0
```

### "Address already in use"
Another process is using port 8080. Either:
1. Stop that process, or
2. Change the port in `app.py` line 495: `app.run(host='0.0.0.0', port=9000, debug=True)`

### "Model file not found"
Run the Jupyter notebook first and execute cell 23 to save the models:
```bash
jupyter notebook log-perserver.ipynb
```

## Current Status

✅ Server is **RUNNING** on http://localhost:8080  
✅ Models loaded successfully (14 features)  
✅ Supported log levels: CRITICAL, INFO, WARNING  

## Example Responses

**Server with Issues:**
- Prediction: Issue  
- Confidence: 99.99%

**Healthy Server:**
- Prediction: Healthy  
- Confidence: 99.97%

---

For more details, see `README.md` or visit http://localhost:8080 for full API documentation.

