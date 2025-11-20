# 🚀 Quick Start Guide - Server Health Prediction API

## Step-by-Step Instructions

### 1️⃣ Train and Save Models (First Time Only)

Open and run the Jupyter notebook:
```bash
jupyter notebook log-perserver.ipynb
```

**Important**: Run these cells in order:
- Cell 2: Import libraries
- Cell 4: Generate training data (with the fixed log level logic)
- Cell 10: Feature engineering and label encoding
- Cell 12-14: Train models
- **Cell 23**: Save models to `server_health_models.pkl` ⭐

### 2️⃣ Start the Flask API Server

```bash
# Make sure you're in the project directory
cd /Users/sidde/PythonProjects/predective-models

# Activate virtual environment
source venv/bin/activate

# Start the server
python app.py
```

You should see:
```
🚀 Starting Server Health Prediction API
📊 Loaded models with 14 features
📝 Supported log levels: ['CRITICAL', 'INFO', 'WARNING']

💡 Access the API documentation at: http://localhost:5000

 * Running on http://0.0.0.0:5000
```

### 3️⃣ Test the API

**Option A: Use the Web Interface**
- Open your browser: http://localhost:5000
- View API documentation and endpoints

**Option B: Run the Test Client**
```bash
# Open a NEW terminal window
cd /Users/sidde/PythonProjects/predective-models
source venv/bin/activate
python test_api.py
```

**Option C: Use curl**
```bash
curl -X POST http://localhost:5000/predict \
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

**Option D: Run the Example Script**
```bash
python example_usage.py
```

## 📁 Files Overview

| File | Purpose |
|------|---------|
| `log-perserver.ipynb` | Train models, analyze data |
| `server_health_models.pkl` | Saved models (generated after training) |
| `app.py` | Flask API server |
| `test_api.py` | Automated test client |
| `example_usage.py` | Python example without API |
| `requirements.txt` | Python dependencies |
| `README.md` | Full documentation |
| `QUICKSTART.md` | This guide |

## 🎯 Common Tasks

### Check API Health
```bash
curl http://localhost:5000/health
```

### Make a Single Prediction
```python
import requests

response = requests.post('http://localhost:5000/predict', json={
    "server_id": "server_001",
    "response_time_ms": 450,
    "cpu_usage": 92,
    "memory_usage": 87,
    "request_count": 60,
    "error_count": 8,
    "status_code": 500,
    "log_level": "CRITICAL"
})

result = response.json()
print(result['predictions'])
```

### Make Batch Predictions
```python
import requests

response = requests.post('http://localhost:5000/predict/batch', json={
    "logs": [
        {"server_id": "server_001", "response_time_ms": 450, ...},
        {"server_id": "server_002", "response_time_ms": 120, ...}
    ]
})

results = response.json()
```

## ⚠️ Troubleshooting

### "Model file not found"
➜ Run the Jupyter notebook first and execute cell 23 to save models

### "Connection refused"
➜ Make sure Flask server is running: `python app.py`

### "Unknown log level" warning
➜ The API handles this automatically with fallback mapping

### Port already in use
➜ Change the port in `app.py`: `app.run(port=8080)`

## 🔄 Updating the Model

When you retrain the model:
1. Run the Jupyter notebook
2. Execute cell 23 to save updated models
3. Restart the Flask server (Ctrl+C, then `python app.py`)

## 📞 API Endpoints Quick Reference

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/` | Documentation page |
| GET | `/health` | Health check |
| GET | `/model/info` | Model information |
| POST | `/predict` | Single prediction |
| POST | `/predict/batch` | Batch predictions |

## ✅ Verification Checklist

- [ ] Virtual environment activated
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] Jupyter notebook executed (especially cell 23)
- [ ] `server_health_models.pkl` file exists
- [ ] Flask server running without errors
- [ ] API responds to health check
- [ ] Test predictions working

---

**Need Help?** Check the full README.md for detailed documentation.

