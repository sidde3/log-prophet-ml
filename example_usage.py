"""
Example Usage: Loading and Using the Saved Models
Demonstrates how to use the models without the Flask API
"""

import pickle
import pandas as pd
import numpy as np
from datetime import datetime

# Load the saved models
print("Loading saved models...")
with open('server_health_models.pkl', 'rb') as f:
    models = pickle.load(f)

print("✓ Models loaded successfully!")
print(f"  Features: {len(models['feature_columns'])}")
print(f"  Log levels: {list(models['label_encoder_log'].classes_)}")

# Extract models and preprocessing objects
rf_model = models['random_forest_model']
gb_model = models['gradient_boosting_model']
scaler = models['scaler']
le_server = models['label_encoder_server']
le_log = models['label_encoder_log']
feature_columns = models['feature_columns']

print("\n" + "="*70)
print("Making Predictions on Sample Server Logs")
print("="*70)

# Example 1: Server with critical issues
print("\n🔴 Example 1: Server with Critical Issues")
print("-" * 70)

server_1 = pd.DataFrame({
    'timestamp': [datetime.now()],
    'server_id': ['server_010'],
    'response_time_ms': [450],
    'cpu_usage': [92],
    'memory_usage': [87],
    'request_count': [60],
    'error_count': [8],
    'status_code': [500],
    'log_level': ['CRITICAL']
})

# Feature engineering
server_1['hour'] = server_1['timestamp'].dt.hour
server_1['day_of_week'] = server_1['timestamp'].dt.dayofweek
server_1['is_weekend'] = (server_1['day_of_week'] >= 5).astype(int)
server_1['resource_score'] = (
    server_1['cpu_usage'] * 0.4 + 
    server_1['memory_usage'] * 0.3 + 
    server_1['response_time_ms'] / 10 * 0.3
)
server_1['error_rate'] = server_1['error_count'] / (server_1['request_count'] + 1)
server_1['has_error_status'] = (server_1['status_code'] >= 400).astype(int)
server_1['server_id_encoded'] = le_server.transform(server_1['server_id'])
server_1['log_level_encoded'] = le_log.transform(server_1['log_level'])

# Prepare features and make predictions
X_1 = server_1[feature_columns]
X_1_scaled = scaler.transform(X_1)

rf_pred_1 = rf_model.predict(X_1_scaled)[0]
rf_prob_1 = rf_model.predict_proba(X_1_scaled)[0][1]

gb_pred_1 = gb_model.predict(X_1_scaled)[0]
gb_prob_1 = gb_model.predict_proba(X_1_scaled)[0][1]

print(f"Server: {server_1['server_id'].iloc[0]}")
print(f"Metrics:")
print(f"  - CPU Usage: {server_1['cpu_usage'].iloc[0]}%")
print(f"  - Memory Usage: {server_1['memory_usage'].iloc[0]}%")
print(f"  - Response Time: {server_1['response_time_ms'].iloc[0]} ms")
print(f"  - Error Count: {server_1['error_count'].iloc[0]}")
print(f"  - Log Level: {server_1['log_level'].iloc[0]}")
print(f"\nPredictions:")
print(f"  🌲 Random Forest: {'⚠️  ISSUE DETECTED' if rf_pred_1 == 1 else '✓ HEALTHY'} (confidence: {rf_prob_1:.1%})")
print(f"  📊 Gradient Boosting: {'⚠️  ISSUE DETECTED' if gb_pred_1 == 1 else '✓ HEALTHY'} (confidence: {gb_prob_1:.1%})")

# Example 2: Healthy server
print("\n🟢 Example 2: Healthy Server")
print("-" * 70)

server_2 = pd.DataFrame({
    'timestamp': [datetime.now()],
    'server_id': ['server_005'],
    'response_time_ms': [85],
    'cpu_usage': [35],
    'memory_usage': [45],
    'request_count': [50],
    'error_count': [0],
    'status_code': [200],
    'log_level': ['INFO']
})

# Feature engineering
server_2['hour'] = server_2['timestamp'].dt.hour
server_2['day_of_week'] = server_2['timestamp'].dt.dayofweek
server_2['is_weekend'] = (server_2['day_of_week'] >= 5).astype(int)
server_2['resource_score'] = (
    server_2['cpu_usage'] * 0.4 + 
    server_2['memory_usage'] * 0.3 + 
    server_2['response_time_ms'] / 10 * 0.3
)
server_2['error_rate'] = server_2['error_count'] / (server_2['request_count'] + 1)
server_2['has_error_status'] = (server_2['status_code'] >= 400).astype(int)
server_2['server_id_encoded'] = le_server.transform(server_2['server_id'])
server_2['log_level_encoded'] = le_log.transform(server_2['log_level'])

# Prepare features and make predictions
X_2 = server_2[feature_columns]
X_2_scaled = scaler.transform(X_2)

rf_pred_2 = rf_model.predict(X_2_scaled)[0]
rf_prob_2 = rf_model.predict_proba(X_2_scaled)[0][1]

gb_pred_2 = gb_model.predict(X_2_scaled)[0]
gb_prob_2 = gb_model.predict_proba(X_2_scaled)[0][1]

print(f"Server: {server_2['server_id'].iloc[0]}")
print(f"Metrics:")
print(f"  - CPU Usage: {server_2['cpu_usage'].iloc[0]}%")
print(f"  - Memory Usage: {server_2['memory_usage'].iloc[0]}%")
print(f"  - Response Time: {server_2['response_time_ms'].iloc[0]} ms")
print(f"  - Error Count: {server_2['error_count'].iloc[0]}")
print(f"  - Log Level: {server_2['log_level'].iloc[0]}")
print(f"\nPredictions:")
print(f"  🌲 Random Forest: {'⚠️  ISSUE DETECTED' if rf_pred_2 == 1 else '✓ HEALTHY'} (confidence: {abs(rf_prob_2 - rf_pred_2):.1%})")
print(f"  📊 Gradient Boosting: {'⚠️  ISSUE DETECTED' if gb_pred_2 == 1 else '✓ HEALTHY'} (confidence: {abs(gb_prob_2 - gb_pred_2):.1%})")

# Example 3: Warning level server
print("\n🟡 Example 3: Server with Warning Signs")
print("-" * 70)

server_3 = pd.DataFrame({
    'timestamp': [datetime.now()],
    'server_id': ['server_015'],
    'response_time_ms': [280],
    'cpu_usage': [78],
    'memory_usage': [72],
    'request_count': [55],
    'error_count': [4],
    'status_code': [404],
    'log_level': ['WARNING']
})

# Feature engineering
server_3['hour'] = server_3['timestamp'].dt.hour
server_3['day_of_week'] = server_3['timestamp'].dt.dayofweek
server_3['is_weekend'] = (server_3['day_of_week'] >= 5).astype(int)
server_3['resource_score'] = (
    server_3['cpu_usage'] * 0.4 + 
    server_3['memory_usage'] * 0.3 + 
    server_3['response_time_ms'] / 10 * 0.3
)
server_3['error_rate'] = server_3['error_count'] / (server_3['request_count'] + 1)
server_3['has_error_status'] = (server_3['status_code'] >= 400).astype(int)
server_3['server_id_encoded'] = le_server.transform(server_3['server_id'])
server_3['log_level_encoded'] = le_log.transform(server_3['log_level'])

# Prepare features and make predictions
X_3 = server_3[feature_columns]
X_3_scaled = scaler.transform(X_3)

rf_pred_3 = rf_model.predict(X_3_scaled)[0]
rf_prob_3 = rf_model.predict_proba(X_3_scaled)[0][1]

gb_pred_3 = gb_model.predict(X_3_scaled)[0]
gb_prob_3 = gb_model.predict_proba(X_3_scaled)[0][1]

print(f"Server: {server_3['server_id'].iloc[0]}")
print(f"Metrics:")
print(f"  - CPU Usage: {server_3['cpu_usage'].iloc[0]}%")
print(f"  - Memory Usage: {server_3['memory_usage'].iloc[0]}%")
print(f"  - Response Time: {server_3['response_time_ms'].iloc[0]} ms")
print(f"  - Error Count: {server_3['error_count'].iloc[0]}")
print(f"  - Log Level: {server_3['log_level'].iloc[0]}")
print(f"\nPredictions:")
print(f"  🌲 Random Forest: {'⚠️  ISSUE DETECTED' if rf_pred_3 == 1 else '✓ HEALTHY'} (confidence: {rf_prob_3:.1%})")
print(f"  📊 Gradient Boosting: {'⚠️  ISSUE DETECTED' if gb_pred_3 == 1 else '✓ HEALTHY'} (confidence: {gb_prob_3:.1%})")

print("\n" + "="*70)
print("✓ Examples completed successfully!")
print("="*70)

