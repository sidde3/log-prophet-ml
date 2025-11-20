# Server Health Prediction API

A Flask-based REST API for predicting server health issues using machine learning models trained on server log data.

## 📋 Overview

This project includes:
- **Jupyter Notebook** (`log-perserver.ipynb`): Training and evaluation of ML models
- **Flask API** (`app.py`): REST API for serving predictions
- **Test Client** (`test_api.py`): Example client for testing the API

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Activate your virtual environment
source venv/bin/activate

# Install required packages
pip install -r requirements.txt
```

### 2. Train and Save Models

First, run the Jupyter notebook to train and save the models:

```bash
jupyter notebook log-perserver.ipynb
```

Run all cells in the notebook. This will create `server_health_models.pkl` containing:
- Random Forest model
- Gradient Boosting model
- Feature scalers and encoders

### 3. Start the Flask API

```bash
python app.py
```

The API will start at `http://localhost:5000`

### 4. Test the API

Open a new terminal and run the test client:

```bash
python test_api.py
```

Or use curl:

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

## 📡 API Endpoints

### GET `/`
Returns API documentation page

### GET `/health`
Health check endpoint

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-11-19T10:30:00",
  "models_loaded": true,
  "model_info": { ... }
}
```

### GET `/model/info`
Get information about loaded models

**Response:**
```json
{
  "status": "success",
  "model_info": {
    "loaded_at": "2024-11-19 10:30:00",
    "feature_count": 14,
    "log_levels": ["CRITICAL", "INFO", "WARNING"]
  },
  "features": [ ... ]
}
```

### POST `/predict`
Make prediction for a single server log entry

**Request Body:**
```json
{
  "server_id": "server_010",
  "response_time_ms": 450,
  "cpu_usage": 92,
  "memory_usage": 87,
  "request_count": 60,
  "error_count": 8,
  "status_code": 500,
  "log_level": "CRITICAL",
  "timestamp": "2024-11-19T10:30:00"  // optional
}
```

**Response:**
```json
{
  "status": "success",
  "predictions": {
    "random_forest": {
      "prediction": "Issue",
      "probability": 0.95,
      "confidence": "high"
    },
    "gradient_boosting": {
      "prediction": "Issue",
      "probability": 0.98,
      "confidence": "high"
    }
  },
  "input_summary": { ... },
  "timestamp": "2024-11-19T10:30:15"
}
```

### POST `/predict/batch`
Make predictions for multiple server log entries (max 100 per request)

**Request Body:**
```json
{
  "logs": [
    {
      "server_id": "server_001",
      "response_time_ms": 450,
      "cpu_usage": 92,
      ...
    },
    {
      "server_id": "server_002",
      "response_time_ms": 120,
      "cpu_usage": 45,
      ...
    }
  ]
}
```

**Response:**
```json
{
  "status": "success",
  "total_logs": 2,
  "successful_predictions": 2,
  "failed_predictions": 0,
  "results": [ ... ],
  "timestamp": "2024-11-19T10:30:15"
}
```

## 📊 Input Features

Required fields for prediction:

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `server_id` | string | Server identifier | "server_010" |
| `response_time_ms` | number | Response time in milliseconds | 450 |
| `cpu_usage` | number | CPU usage percentage (0-100) | 92 |
| `memory_usage` | number | Memory usage percentage (0-100) | 87 |
| `request_count` | number | Number of requests | 60 |
| `error_count` | number | Number of errors | 8 |
| `status_code` | number | HTTP status code | 500 |
| `log_level` | string | Log severity level | "CRITICAL", "ERROR", "WARNING", "INFO" |
| `timestamp` | string | ISO format timestamp (optional) | "2024-11-19T10:30:00" |

## 🔧 Configuration

### Change Port

Edit `app.py`:
```python
app.run(host='0.0.0.0', port=8080, debug=True)
```

### Production Deployment

For production, use a WSGI server like Gunicorn:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## 🧪 Testing

Run the comprehensive test suite:

```bash
python test_api.py
```

This will test:
- Health check endpoint
- Model info endpoint
- Single predictions (both healthy and issue cases)
- Batch predictions
- Error handling

## 📦 Project Structure

```
predective-models/
├── app.py                      # Flask API application
├── test_api.py                 # Test client
├── log-perserver.ipynb        # Jupyter notebook for training
├── server_health_models.pkl   # Saved models (generated)
├── requirements.txt           # Python dependencies
├── README.md                  # This file
└── venv/                      # Virtual environment
```

## 🐛 Troubleshooting

### Models not found error

Make sure you've run the Jupyter notebook and generated `server_health_models.pkl`:
```bash
jupyter notebook log-perserver.ipynb
# Run all cells, especially the model saving cell
```

### Connection refused

Make sure the Flask server is running:
```bash
python app.py
```

### Unknown server_id or log_level

The API handles unknown values gracefully using fallback encoding. Check the console for warnings.

## 📝 Model Performance

- **Random Forest**: High accuracy, good for parallel processing
- **Gradient Boosting**: Often higher accuracy, sequential processing

Both models are trained on features including:
- Response time
- CPU and memory usage
- Error counts and rates
- Time-based patterns
- Status codes

## 🔐 Security Notes

For production use:
- Add authentication (API keys, OAuth)
- Implement rate limiting
- Use HTTPS
- Add input validation and sanitization
- Set up logging and monitoring

## 📄 License

This project is for educational and demonstration purposes.

## 🤝 Contributing

Feel free to submit issues and enhancement requests!

