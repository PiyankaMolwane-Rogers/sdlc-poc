#!/usr/bin/env python3
"""
Enhanced Consistency Test Script
Tests maximum deterministic behavior with multiple validation methods
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.ModelAdapter.azure.views import azure_adapter_view
import hashlib
import time
import json

def test_consistency():
    """Test if same input produces same output with enhanced validation"""
    
    print("🧪 ENHANCED CONSISTENCY TEST STARTING")
    print("="*60)
    
    # Simple, deterministic test prompt
    test_prompt = """Generate exactly one test case:
    
    Test_ID: TC001_APITest
    Title: API Validation Test
    Steps: 1. Send API request 2. Check response
    Expected_Result: Success response received"""
    
    print(f"📝 Test prompt: {test_prompt}")
    print("="*60)
    
    responses = []
    hashes = []
    normalized_hashes = []
    
    # Run 5 tests for better validation
    for i in range(5):
        print(f"\n🔄 RUN {i+1}/5:")
        
        response = azure_adapter_view(test_prompt)
        
        # Multiple hash methods
        response_hash = hashlib.md5(response.encode()).hexdigest()[:8]
        normalized_response = ' '.join(response.split())
        normalized_hash = hashlib.md5(normalized_response.encode()).hexdigest()[:8]
        
        responses.append(response)
        hashes.append(response_hash)
        normalized_hashes.append(normalized_hash)
        
        print(f"   Raw Hash: {response_hash}")
        print(f"   Normalized Hash: {normalized_hash}")
        print(f"   Length: {len(response)} chars")
        
        time.sleep(2)  # Longer delay between calls
    
    print("\n" + "="*60)
    print("📊 ENHANCED CONSISTENCY RESULTS:")
    
    # Check raw consistency
    unique_raw = set(hashes)
    unique_normalized = set(normalized_hashes)
    
    print(f"\n🔍 RAW CONSISTENCY:")
    if len(unique_raw) == 1:
        print("✅ PERFECT: All raw responses identical!")
        print(f"   Common hash: {hashes[0]}")
    else:
        print(f"❌ INCONSISTENT: {len(unique_raw)} different raw responses")
        for i, h in enumerate(hashes):
            print(f"   Run {i+1}: {h}")
    
    print(f"\n🔍 NORMALIZED CONSISTENCY:")
    if len(unique_normalized) == 1:
        print("✅ PERFECT: All normalized responses identical!")
        print(f"   Common normalized hash: {normalized_hashes[0]}")
    else:
        print(f"❌ INCONSISTENT: {len(unique_normalized)} different normalized responses")
        for i, h in enumerate(normalized_hashes):
            print(f"   Run {i+1}: {h}")
    
    # Overall assessment
    print(f"\n🎯 OVERALL ASSESSMENT:")
    if len(unique_raw) == 1:
        print("🟢 MAXIMUM DETERMINISM ACHIEVED")
        success_rate = 100
    elif len(unique_normalized) == 1:
        print("🟡 CONTENT DETERMINISM ACHIEVED (formatting varies)")
        success_rate = 80
    else:
        print("🔴 DETERMINISM FAILED")
        success_rate = 0
    
    print(f"📈 Consistency Rate: {success_rate}%")
    print("="*60)
    
    return len(unique_raw) == 1

if __name__ == "__main__":
    test_consistency()