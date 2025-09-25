#!/usr/bin/env python3
"""
Simple test script to demonstrate the Text Analysis API functionality
"""

import requests
import json
import time

API_BASE = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("Testing health endpoint...")
    response = requests.get(f"{API_BASE}/health")
    print(f"Health check: {response.status_code} - {response.json()}")
    return response.status_code == 200

def test_analyze():
    """Test text analysis endpoint"""
    print("\nTesting text analysis...")
    
    test_text = """
    Artificial intelligence is revolutionizing the healthcare industry by enabling 
    faster and more accurate diagnosis of diseases. Machine learning algorithms 
    can analyze medical images, predict patient outcomes, and assist doctors in 
    making better treatment decisions. This technology has the potential to 
    improve patient care while reducing costs and medical errors.
    """
    
    payload = {"text": test_text}
    response = requests.post(f"{API_BASE}/analyze", json=payload)
    
    if response.status_code == 200:
        result = response.json()
        print(f"Analysis successful!")
        print(f"Summary: {result['summary']}")
        print(f"Title: {result['title']}")
        print(f"Topics: {result['topics']}")
        print(f"Sentiment: {result['sentiment']}")
        print(f"Keywords: {result['keywords']}")
        print(f"Confidence: {result['confidence_score']}")
        return result['id']
    else:
        print(f"Analysis failed: {response.status_code} - {response.text}")
        return None

def test_search():
    """Test search functionality"""
    print("\nTesting search functionality...")
    
    # Search by topic
    response = requests.get(f"{API_BASE}/search?topic=healthcare")
    if response.status_code == 200:
        results = response.json()
        print(f"Search by topic 'healthcare': {results['count']} results")
    else:
        print(f"Search failed: {response.status_code}")
    
    # Search by keyword
    response = requests.get(f"{API_BASE}/search?keyword=artificial")
    if response.status_code == 200:
        results = response.json()
        print(f"Search by keyword 'artificial': {results['count']} results")
    else:
        print(f"Search failed: {response.status_code}")

def test_edge_cases():
    """Test edge cases"""
    print("\nTesting edge cases...")
    
    # Test empty input
    print("Testing empty input...")
    response = requests.post(f"{API_BASE}/analyze", json={"text": ""})
    print(f"Empty input response: {response.status_code} - {response.json()}")
    
    # Test very short input
    print("Testing short input...")
    response = requests.post(f"{API_BASE}/analyze", json={"text": "Hi"})
    if response.status_code == 200:
        result = response.json()
        print(f"Short input processed: {result['summary']}")

def main():
    """Run all tests"""
    print("Text Analysis API Test Suite")
    print("=" * 40)
    
    # Wait a moment for server to start
    time.sleep(2)
    
    # Test health endpoint
    if not test_health():
        print("Health check failed. Make sure the API is running.")
        return
    
    # Test analysis
    analysis_id = test_analyze()
    
    # Test search
    test_search()
    
    # Test edge cases
    test_edge_cases()
    
    print("\n" + "=" * 40)
    print("Test suite completed!")

if __name__ == "__main__":
    main()
