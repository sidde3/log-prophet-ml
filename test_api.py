"""
Test client for Server Health Prediction API
Demonstrates how to make requests to the API
"""

import requests
import json
from datetime import datetime

# API base URL
BASE_URL = "http://localhost:8080"

def test_health_check():
    """Test the health check endpoint"""
    print("\n" + "="*60)
    print("Testing Health Check Endpoint")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200


def test_model_info():
    """Test the model info endpoint"""
    print("\n" + "="*60)
    print("Testing Model Info Endpoint")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/model/info")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200


def test_single_prediction():
    """Test single prediction endpoint"""
    print("\n" + "="*60)
    print("Testing Single Prediction - Server with Issues")
    print("="*60)
    
    # Test case 1: Server with issues (high CPU, memory, errors)
    log_data = {
        "server_id": "server_010",
        "response_time_ms": 450,
        "cpu_usage": 92,
        "memory_usage": 87,
        "request_count": 60,
        "error_count": 8,
        "status_code": 500,
        "log_level": "CRITICAL",
        "timestamp": datetime.now().isoformat()
    }
    
    print(f"Input: {json.dumps(log_data, indent=2)}")
    
    response = requests.post(
        f"{BASE_URL}/predict",
        json=log_data,
        headers={'Content-Type': 'application/json'}
    )
    
    print(f"\nStatus Code: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"\nResponse: {json.dumps(result, indent=2)}")
        
        # Print predictions in a user-friendly format
        print("\n📊 Prediction Results:")
        print(f"  Random Forest: {result['predictions']['random_forest']['prediction']} "
              f"(probability: {result['predictions']['random_forest']['probability']:.2%})")
        print(f"  Gradient Boosting: {result['predictions']['gradient_boosting']['prediction']} "
              f"(probability: {result['predictions']['gradient_boosting']['probability']:.2%})")
    else:
        print(f"Error: {response.text}")
    
    return response.status_code == 200


def test_healthy_server():
    """Test prediction for a healthy server"""
    print("\n" + "="*60)
    print("Testing Single Prediction - Healthy Server")
    print("="*60)
    
    # Test case 2: Healthy server (low CPU, memory, no errors)
    log_data = {
        "server_id": "server_005",
        "response_time_ms": 120,
        "cpu_usage": 45,
        "memory_usage": 55,
        "request_count": 45,
        "error_count": 1,
        "status_code": 200,
        "log_level": "INFO"
    }
    
    print(f"Input: {json.dumps(log_data, indent=2)}")
    
    response = requests.post(
        f"{BASE_URL}/predict",
        json=log_data,
        headers={'Content-Type': 'application/json'}
    )
    
    print(f"\nStatus Code: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"\nResponse: {json.dumps(result, indent=2)}")
        
        print("\n📊 Prediction Results:")
        print(f"  Random Forest: {result['predictions']['random_forest']['prediction']} "
              f"(probability: {result['predictions']['random_forest']['probability']:.2%})")
        print(f"  Gradient Boosting: {result['predictions']['gradient_boosting']['prediction']} "
              f"(probability: {result['predictions']['gradient_boosting']['probability']:.2%})")
    else:
        print(f"Error: {response.text}")
    
    return response.status_code == 200


def test_batch_prediction():
    """Test batch prediction endpoint"""
    print("\n" + "="*60)
    print("Testing Batch Prediction - Multiple Servers")
    print("="*60)
    
    logs = [
        {
            "server_id": "server_001",
            "response_time_ms": 450,
            "cpu_usage": 92,
            "memory_usage": 87,
            "request_count": 60,
            "error_count": 8,
            "status_code": 500,
            "log_level": "CRITICAL"
        },
        {
            "server_id": "server_002",
            "response_time_ms": 120,
            "cpu_usage": 45,
            "memory_usage": 55,
            "request_count": 45,
            "error_count": 1,
            "status_code": 200,
            "log_level": "INFO"
        },
        {
            "server_id": "server_003",
            "response_time_ms": 300,
            "cpu_usage": 75,
            "memory_usage": 70,
            "request_count": 50,
            "error_count": 4,
            "status_code": 404,
            "log_level": "WARNING"
        }
    ]
    
    print(f"Sending {len(logs)} log entries...")
    
    response = requests.post(
        f"{BASE_URL}/predict/batch",
        json={"logs": logs},
        headers={'Content-Type': 'application/json'}
    )
    
    print(f"\nStatus Code: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"\nTotal logs processed: {result['total_logs']}")
        print(f"Successful predictions: {result['successful_predictions']}")
        print(f"Failed predictions: {result['failed_predictions']}")
        
        print("\n📊 Batch Results:")
        for res in result['results']:
            print(f"\n  Server: {res['server_id']}")
            print(f"    RF: {res['random_forest']['prediction']} ({res['random_forest']['probability']:.2%})")
            print(f"    GB: {res['gradient_boosting']['prediction']} ({res['gradient_boosting']['probability']:.2%})")
    else:
        print(f"Error: {response.text}")
    
    return response.status_code == 200


def test_error_handling():
    """Test error handling with missing fields"""
    print("\n" + "="*60)
    print("Testing Error Handling - Missing Fields")
    print("="*60)
    
    # Incomplete data (missing required fields)
    incomplete_data = {
        "server_id": "server_010",
        "cpu_usage": 92
        # Missing other required fields
    }
    
    response = requests.post(
        f"{BASE_URL}/predict",
        json=incomplete_data,
        headers={'Content-Type': 'application/json'}
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    # Should return 400 error
    return response.status_code == 400


def run_all_tests():
    """Run all tests"""
    print("\n" + "="*60)
    print("🧪 Server Health Prediction API - Test Suite")
    print("="*60)
    print(f"Testing API at: {BASE_URL}")
    
    tests = [
        ("Health Check", test_health_check),
        ("Model Info", test_model_info),
        ("Single Prediction (Issue)", test_single_prediction),
        ("Single Prediction (Healthy)", test_healthy_server),
        ("Batch Prediction", test_batch_prediction),
        ("Error Handling", test_error_handling)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            passed = test_func()
            results.append((test_name, passed))
        except requests.exceptions.ConnectionError:
            print(f"\n❌ Error: Could not connect to API at {BASE_URL}")
            print("   Make sure the Flask server is running: python app.py")
            return
        except Exception as e:
            print(f"\n❌ Error running test '{test_name}': {e}")
            results.append((test_name, False))
    
    # Print summary
    print("\n" + "="*60)
    print("📋 Test Summary")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASSED" if result else "✗ FAILED"
        print(f"{status}: {test_name}")
    
    print(f"\n{'='*60}")
    print(f"Results: {passed}/{total} tests passed")
    print("="*60)


if __name__ == "__main__":
    run_all_tests()

