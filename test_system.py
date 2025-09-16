# Basic system tests

import pytest
import requests
import json
import time

BASE_URL = "http://localhost:5000"

def test_health_check():
    """Test the health check endpoint"""
    response = requests.get(f"{BASE_URL}/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data['status'] == 'healthy'

def test_crop_recommendations():
    """Test crop recommendations endpoint"""
    payload = {
        "latitude": 19.0760,
        "longitude": 72.8777,
        "language": "en"
    }
    
    response = requests.post(f"{BASE_URL}/api/crop-recommendations", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert 'crop_recommendations' in data
    assert len(data['crop_recommendations']) > 0

def test_voice_query():
    """Test voice query processing"""
    payload = {
        "query": "What crop should I plant this season?",
        "language": "en"
    }
    
    response = requests.post(f"{BASE_URL}/api/voice-query", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert 'response' in data

def test_weather_data():
    """Test weather data endpoint"""
    payload = {
        "latitude": 19.0760,
        "longitude": 72.8777,
        "days": 5
    }
    
    response = requests.post(f"{BASE_URL}/api/weather", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert 'current' in data
    assert 'forecast' in data

def test_soil_data():
    """Test soil data endpoint"""
    payload = {
        "latitude": 19.0760,
        "longitude": 72.8777
    }
    
    response = requests.post(f"{BASE_URL}/api/soil-data", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert 'satellite_data' in data

def test_supported_languages():
    """Test supported languages endpoint"""
    response = requests.get(f"{BASE_URL}/api/supported-languages")
    assert response.status_code == 200
    data = response.json()
    assert 'languages' in data
    assert 'en' in data['languages']

if __name__ == "__main__":
    print("Running basic system tests...")
    
    # Wait for server to start
    time.sleep(2)
    
    try:
        test_health_check()
        print("✓ Health check passed")
        
        test_crop_recommendations()
        print("✓ Crop recommendations test passed")
        
        test_voice_query()
        print("✓ Voice query test passed")
        
        test_weather_data()
        print("✓ Weather data test passed")
        
        test_soil_data()
        print("✓ Soil data test passed")
        
        test_supported_languages()
        print("✓ Supported languages test passed")
        
        print("\nAll tests passed! ✓")
        
    except Exception as e:
        print(f"Test failed: {e}")
