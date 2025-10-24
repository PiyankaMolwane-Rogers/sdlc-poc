import os, re
import logging
import requests

import app.config as config
from app.utils import json_response
from app.utils.response_cache import response_cache
import time
import shutil
# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# REMOVED: Direct OpenAI import - now using APIM only

def gpt_inference(input_prompt):
    """APIM inference - replaces direct OpenAI"""
    print(f"🚀 gpt_inference() CALLED")
    print(f"   Input prompt length: {len(input_prompt)} chars")
    
    if not input_prompt or len(input_prompt.strip()) == 0:
        print(f"   ❌ Empty input prompt provided")
        raise ValueError("Empty input prompt")
    
    # Limit prompt size for security
    if len(input_prompt) > 50000:
        print(f"   ⚠️ Truncating prompt from {len(input_prompt)} to 50,000 chars")
        input_prompt = input_prompt[:50000] + "...[truncated]"
    
    logger.info('APIM inference started (replacing direct OpenAI)')
    print(f"   🔍 Calling APIM...")
    
    # Use APIM instead of direct OpenAI
    try:
        from app.ModelAdapter.azure.apim_views import apim_gpt_inference
        result = apim_gpt_inference(input_prompt)
        print(f"   ✅ APIM call successful: {len(str(result)) if result else 0} chars")
        return result
    except Exception as apim_error:
        print(f"   ❌ APIM call failed: {apim_error}")
        logger.error(f"APIM call failed: {apim_error}")
        raise ValueError(f"APIM inference failed: {apim_error}")

def generate_mock_test_cases(prompt):
    """Generate mock test cases for testing when OpenAI API is not available"""
    return """
Test Case 1: Valid Login

Objective: Verify that a user can log in with valid credentials.
Steps:
1. Navigate to the login page
2. Enter valid username/email
3. Enter valid password
4. Click the login button
Expected Result: User is successfully logged in and redirected to the dashboard.

Test Case 2: Invalid Password

Objective: Verify that login fails with an invalid password.
Steps:
1. Navigate to the login page
2. Enter valid username/email
3. Enter invalid password
4. Click the login button
Expected Result: Error message is displayed and user remains on the login page.

Test Case 3: Account Lockout

Objective: Verify that account is locked after multiple failed login attempts.
Steps:
1. Navigate to the login page
2. Enter valid username/email
3. Enter invalid password
4. Click the login button
5. Repeat steps 3-4 multiple times
Expected Result: Account is locked after predefined number of attempts and user is notified.
"""

def azure_adapter_view(prompt_input, temp=0.7, max_tokens=10000, top_p=0.95, frequency_penalty=0, presence_penalty=0, system_msg="You are a helpful assistant."):
    print(f"📞 azure_adapter_view() CALLED")
    print(f"   Prompt length: {len(str(prompt_input))} chars")
    print(f"   Prompt preview: {str(prompt_input)[:100]}...")
    
    response_text = None
    try:
        # Input validation
        if not prompt_input or len(str(prompt_input).strip()) == 0:
            print(f"   ❌ No input provided")
            return "No input provided"
        
        # Check cache first for guaranteed consistency
        print(f"   🔍 Checking cache...")
        cached_response = response_cache.get_response(prompt_input)
        if cached_response:
            print(f"   💾 Cache HIT: Using cached response ({len(cached_response)} chars)")
            return cached_response
        else:
            print(f"   🔄 Cache MISS: Making new API call")
        
        # Use APIM with parameters
        print(f"   🚀 Calling gpt_inference()...")
        gpt_response = gpt_inference(prompt_input)
        response_text = gpt_response
        print(f"   ✅ gpt_inference() completed: {len(str(response_text)) if response_text else 0} chars")
        
        # Store in cache for future consistency
        if response_text:
            print(f"   💾 Storing response in cache...")
            response_cache.store_response(prompt_input, response_text)
            print(f"   ✅ Response cached successfully")
        
        print(f"   📥 Final response: {len(str(response_text)) if response_text else 0} chars")
        print(f"   📄 Response preview: {str(response_text)[:200]}{'...' if len(str(response_text)) > 200 else ''}")
        
        # Check if response is None or empty
        if not response_text:
            print(f"   ⚠️ Empty response from API")
            raise ValueError("Empty response from OpenAI API")
    except Exception as e:
        error_str = str(e).lower()
        if 'rate limit' in error_str:
            print(f"   ⏰ Rate limit error: {e}")
        elif 'authentication' in error_str:
            print(f"   🔐 Authentication error: {e}")
        else:
            print(f"   ❌ API error: {e}")
        
        raise e  # Re-raise the original error

    print(f"   ✅ azure_adapter_view() COMPLETED: {len(str(response_text)) if response_text else 0} chars")
    return response_text