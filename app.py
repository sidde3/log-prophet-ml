"""
Server Health Prediction API
A Flask application for serving predictions from trained ML models
"""

from flask import Flask, request, jsonify, render_template_string
import pickle
import pandas as pd
import numpy as np
from datetime import datetime
import os

app = Flask(__name__)

# Global variables to store loaded models
models = None
model_info = {}

def load_models():
    """Load the saved models and preprocessing objects"""
    global models, model_info
    
    model_file = 'server_health_models.pkl'
    
    if not os.path.exists(model_file):
        raise FileNotFoundError(f"Model file '{model_file}' not found. Please train and save models first.")
    
    print(f"Loading models from {model_file}...")
    with open(model_file, 'rb') as f:
        models = pickle.load(f)
    
    model_info = {
        'loaded_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'feature_count': len(models['feature_columns']),
        'server_classes': len(models['label_encoder_server'].classes_),
        'log_level_classes': list(models['label_encoder_log'].classes_)
    }
    
    print("✓ Models loaded successfully!")
    print(f"  - Features: {model_info['feature_count']}")
    print(f"  - Log levels: {model_info['log_level_classes']}")


def preprocess_log_data(log_data):
    """
    Preprocess incoming log data for prediction
    
    Parameters:
    log_data (dict): Dictionary containing server log information
    
    Returns:
    pd.DataFrame: Preprocessed features ready for model input
    """
    # Create DataFrame from input
    df = pd.DataFrame([log_data])
    
    # Parse timestamp if it's a string
    if 'timestamp' in df.columns and isinstance(df['timestamp'].iloc[0], str):
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    elif 'timestamp' not in df.columns:
        df['timestamp'] = datetime.now()
    
    # Extract time-based features
    df['hour'] = df['timestamp'].dt.hour
    df['day_of_week'] = df['timestamp'].dt.dayofweek
    df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
    
    # Create resource utilization score
    df['resource_score'] = (
        df['cpu_usage'] * 0.4 + 
        df['memory_usage'] * 0.3 + 
        df['response_time_ms'] / 10 * 0.3
    )
    
    # Calculate error rate
    df['error_rate'] = df['error_count'] / (df['request_count'] + 1)
    
    # High status code indicator
    df['has_error_status'] = (df['status_code'] >= 400).astype(int)
    
    # Encode categorical variables with error handling
    le_server = models['label_encoder_server']
    le_log = models['label_encoder_log']
    
    # Handle server_id encoding
    try:
        df['server_id_encoded'] = le_server.transform(df['server_id'])
    except ValueError:
        print(f"Warning: Unknown server_id '{df['server_id'].iloc[0]}', using default encoding")
        df['server_id_encoded'] = 0
    
    # Handle log_level encoding
    try:
        df['log_level_encoded'] = le_log.transform(df['log_level'])
    except ValueError:
        print(f"Warning: Unknown log_level '{df['log_level'].iloc[0]}', using default encoding")
        # Map to closest severity
        severity_mapping = {'INFO': 'INFO', 'WARNING': 'WARNING', 'ERROR': 'CRITICAL', 'CRITICAL': 'CRITICAL'}
        fallback_level = severity_mapping.get(df['log_level'].iloc[0], 'INFO')
        if fallback_level in le_log.classes_:
            df['log_level_encoded'] = le_log.transform([fallback_level])[0]
        else:
            df['log_level_encoded'] = int(np.median(range(len(le_log.classes_))))
    
    # Select features in correct order
    feature_columns = models['feature_columns']
    X = df[feature_columns]
    
    # Scale features
    scaler = models['scaler']
    X_scaled = scaler.transform(X)
    
    return X_scaled, df


@app.route('/')
def home():
    """Home page with API documentation"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Server Health Prediction API</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 1200px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f5f5f5;
            }
            .container {
                background-color: white;
                padding: 30px;
                border-radius: 10px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }
            h1 {
                color: #2c3e50;
                border-bottom: 3px solid #3498db;
                padding-bottom: 10px;
            }
            h2 {
                color: #34495e;
                margin-top: 30px;
            }
            .endpoint {
                background-color: #ecf0f1;
                padding: 15px;
                margin: 15px 0;
                border-radius: 5px;
                border-left: 4px solid #3498db;
            }
            .method {
                display: inline-block;
                padding: 5px 10px;
                background-color: #3498db;
                color: white;
                border-radius: 3px;
                font-weight: bold;
                margin-right: 10px;
            }
            .method.get { background-color: #2ecc71; }
            .method.post { background-color: #3498db; }
            pre {
                background-color: #2c3e50;
                color: #ecf0f1;
                padding: 15px;
                border-radius: 5px;
                overflow-x: auto;
            }
            .info {
                background-color: #e8f5e9;
                padding: 15px;
                border-radius: 5px;
                border-left: 4px solid #4caf50;
                margin: 20px 0;
            }
            .status {
                color: #27ae60;
                font-weight: bold;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🏥 Server Health Prediction API</h1>
            
            <div class="info">
                <strong>Status:</strong> <span class="status">✓ Online</span><br>
                <strong>Model Loaded:</strong> {{ loaded_at }}<br>
                <strong>Features:</strong> {{ feature_count }}<br>
                <strong>Log Levels:</strong> {{ log_level_classes }}
            </div>
            
            <h2>📚 API Endpoints</h2>
            
            <div class="endpoint">
                <span class="method get">GET</span>
                <strong>/</strong>
                <p>This page - API documentation</p>
            </div>
            
            <div class="endpoint">
                <span class="method get">GET</span>
                <strong>/health</strong>
                <p>Check API health status</p>
            </div>
            
            <div class="endpoint">
                <span class="method post">POST</span>
                <strong>/predict</strong>
                <p>Make a prediction for a single server log entry</p>
                <strong>Request Body (JSON):</strong>
                <pre>{
  "server_id": "server_010",
  "response_time_ms": 450,
  "cpu_usage": 92,
  "memory_usage": 87,
  "request_count": 60,
  "error_count": 8,
  "status_code": 500,
  "log_level": "CRITICAL",
  "timestamp": "2024-11-19T10:30:00"  // optional
}</pre>
                <strong>Response:</strong>
                <pre>{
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
}</pre>
            </div>
            
            <div class="endpoint">
                <span class="method post">POST</span>
                <strong>/predict/batch</strong>
                <p>Make predictions for multiple server log entries</p>
                <strong>Request Body (JSON):</strong>
                <pre>{
  "logs": [
    {
      "server_id": "server_010",
      "response_time_ms": 450,
      ...
    },
    {
      "server_id": "server_005",
      "response_time_ms": 120,
      ...
    }
  ]
}</pre>
            </div>
            
            <div class="endpoint">
                <span class="method get">GET</span>
                <strong>/model/info</strong>
                <p>Get information about the loaded model</p>
            </div>
            
            <h2>🧪 Test the API</h2>
            <p>Use curl, Postman, or any HTTP client to test the API:</p>
            <pre>curl -X POST http://localhost:8080/predict \\
  -H "Content-Type: application/json" \\
  -d '{
    "server_id": "server_010",
    "response_time_ms": 450,
    "cpu_usage": 92,
    "memory_usage": 87,
    "request_count": 60,
    "error_count": 8,
    "status_code": 500,
    "log_level": "CRITICAL"
  }'</pre>
        </div>
    </body>
    </html>
    """
    return render_template_string(html, **model_info)


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'models_loaded': models is not None,
        'model_info': model_info
    })


@app.route('/model/info', methods=['GET'])
def model_info_endpoint():
    """Get model information"""
    if models is None:
        return jsonify({'error': 'Models not loaded'}), 500
    
    return jsonify({
        'status': 'success',
        'model_info': model_info,
        'features': models['feature_columns'],
        'server_classes_count': len(models['label_encoder_server'].classes_),
        'log_levels': list(models['label_encoder_log'].classes_)
    })


@app.route('/predict', methods=['POST'])
def predict():
    """Make prediction for a single log entry"""
    try:
        # Get JSON data from request
        if not request.is_json:
            return jsonify({'error': 'Content-Type must be application/json'}), 400
        
        log_data = request.get_json()
        
        # Validate required fields
        required_fields = ['server_id', 'response_time_ms', 'cpu_usage', 'memory_usage', 
                          'request_count', 'error_count', 'status_code', 'log_level']
        
        missing_fields = [field for field in required_fields if field not in log_data]
        if missing_fields:
            return jsonify({
                'error': 'Missing required fields',
                'missing_fields': missing_fields,
                'required_fields': required_fields
            }), 400
        
        # Preprocess data
        X_scaled, df_processed = preprocess_log_data(log_data)
        
        # Make predictions with both models
        rf_model = models['random_forest_model']
        gb_model = models['gradient_boosting_model']
        
        rf_pred = rf_model.predict(X_scaled)[0]
        rf_prob = rf_model.predict_proba(X_scaled)[0][1]
        
        gb_pred = gb_model.predict(X_scaled)[0]
        gb_prob = gb_model.predict_proba(X_scaled)[0][1]
        
        # Determine confidence level
        def get_confidence(prob):
            if prob > 0.8 or prob < 0.2:
                return 'high'
            elif prob > 0.6 or prob < 0.4:
                return 'medium'
            else:
                return 'low'
        
        # Prepare response
        response = {
            'status': 'success',
            'predictions': {
                'random_forest': {
                    'prediction': 'Issue' if rf_pred == 1 else 'Healthy',
                    'probability': float(rf_prob),
                    'confidence': get_confidence(rf_prob)
                },
                'gradient_boosting': {
                    'prediction': 'Issue' if gb_pred == 1 else 'Healthy',
                    'probability': float(gb_prob),
                    'confidence': get_confidence(gb_prob)
                }
            },
            'input_summary': {
                'server_id': log_data['server_id'],
                'cpu_usage': log_data['cpu_usage'],
                'memory_usage': log_data['memory_usage'],
                'error_count': log_data['error_count'],
                'log_level': log_data['log_level']
            },
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({
            'error': 'Prediction failed',
            'message': str(e)
        }), 500


@app.route('/predict/batch', methods=['POST'])
def predict_batch():
    """Make predictions for multiple log entries"""
    try:
        if not request.is_json:
            return jsonify({'error': 'Content-Type must be application/json'}), 400
        
        data = request.get_json()
        
        if 'logs' not in data or not isinstance(data['logs'], list):
            return jsonify({'error': 'Request must contain a "logs" array'}), 400
        
        logs = data['logs']
        
        if len(logs) == 0:
            return jsonify({'error': 'Logs array is empty'}), 400
        
        if len(logs) > 100:
            return jsonify({'error': 'Maximum 100 logs per batch request'}), 400
        
        # Process each log
        results = []
        errors = []
        
        for idx, log_data in enumerate(logs):
            try:
                # Preprocess data
                X_scaled, df_processed = preprocess_log_data(log_data)
                
                # Make predictions
                rf_model = models['random_forest_model']
                gb_model = models['gradient_boosting_model']
                
                rf_pred = rf_model.predict(X_scaled)[0]
                rf_prob = rf_model.predict_proba(X_scaled)[0][1]
                
                gb_pred = gb_model.predict(X_scaled)[0]
                gb_prob = gb_model.predict_proba(X_scaled)[0][1]
                
                results.append({
                    'index': idx,
                    'server_id': log_data.get('server_id'),
                    'random_forest': {
                        'prediction': 'Issue' if rf_pred == 1 else 'Healthy',
                        'probability': float(rf_prob)
                    },
                    'gradient_boosting': {
                        'prediction': 'Issue' if gb_pred == 1 else 'Healthy',
                        'probability': float(gb_prob)
                    }
                })
            
            except Exception as e:
                errors.append({
                    'index': idx,
                    'error': str(e)
                })
        
        response = {
            'status': 'success',
            'total_logs': len(logs),
            'successful_predictions': len(results),
            'failed_predictions': len(errors),
            'results': results,
            'timestamp': datetime.now().isoformat()
        }
        
        if errors:
            response['errors'] = errors
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({
            'error': 'Batch prediction failed',
            'message': str(e)
        }), 500


if __name__ == '__main__':
    # Load models on startup
    try:
        load_models()
        print("\n" + "="*60)
        print("🚀 Starting Server Health Prediction API")
        print("="*60)
        print(f"📊 Loaded models with {model_info['feature_count']} features")
        print(f"📝 Supported log levels: {model_info['log_level_classes']}")
        print("\n💡 Access the API documentation at: http://localhost:8080")
        print("="*60 + "\n")
        
        # Run Flask app (using port 8080 to avoid conflict with macOS AirPlay on port 5000)
        app.run(host='0.0.0.0', port=8080, debug=True)
    
    except FileNotFoundError as e:
        print(f"\n❌ Error: {e}")
        print("Please run the Jupyter notebook first to train and save the models.")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")

