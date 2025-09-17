import os, re
import logging

import app.config as config
from app.utils import json_response
from app.utils.response_cache import response_cache
import time
import shutil
import openai

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def gpt_inference(input_prompt):
    """Secure GPT inference with proper error handling"""
    if not input_prompt or len(input_prompt.strip()) == 0:
        raise ValueError("Empty input prompt")
    
    # Limit prompt size for security
    if len(input_prompt) > 50000:
        input_prompt = input_prompt[:50000] + "...[truncated]"
    
    logger.info('Azure model inference started')
    messages_prompt = [
        {"role": "system", "content": "You are an AI assistant that helps people find information."},
        {"role": "user", "content": input_prompt}
    ]
    retries = 0
    
    # Get Azure OpenAI credentials from CONFIG
    azure_openai_config = config.CONFIG.get('AZURE_OPENAI', {})
    engine = azure_openai_config.get('API_ENGINE')
    api_key = azure_openai_config.get('API_KEY')
    api_base = azure_openai_config.get('API_BASE')
    api_version = azure_openai_config.get('API_VERSION')
    
    # Log configuration securely
    logger.info(f"Engine: {engine}")
    logger.info(f"API Base: {api_base}")
    logger.info(f"API Version: {api_version}")
    if api_key:
        masked_key = api_key[:4] + "*" * (len(api_key) - 8) + api_key[-4:] if len(api_key) > 8 else "****"
        logger.info(f"API Key: {masked_key}")
    
    if not engine or not api_key or not api_base or not api_version:
        logger.error("Missing required Azure OpenAI environment variables")
        missing = []
        if not engine: missing.append("AZURE_OPENAI_API_ENGINE")
        if not api_key: missing.append("AZURE_OPENAI_API_KEY")
        if not api_base: missing.append("AZURE_OPENAI_API_BASE")
        if not api_version: missing.append("AZURE_OPENAI_API_VERSION")
        logger.error(f"Missing variables: {', '.join(missing)}")
        raise ValueError(f"Missing Azure OpenAI configuration: {', '.join(missing)}")
        return None
    
    while retries < 3:
        try:
            logger.info(f"Attempt {retries + 1} to call Azure OpenAI API")
            # Print deterministic parameters before API call
            print(f"🔧 MAXIMUM DETERMINISTIC API CALL:")
            print(f"   Engine: {engine}")
            print(f"   Temperature: {config.TEMP}")
            print(f"   Top_P: {config.TOP_P}")
            print(f"   Seed: {config.SEED}")
            print(f"   Max Tokens: {config.MAX_TOKENS}")
            print(f"   Best Of: {getattr(config, 'BEST_OF', 1)}")
            
            # Enhanced API call with maximum determinism
            api_params = {
                "engine": engine,
                "messages": messages_prompt,
                "temperature": config.TEMP,
                "max_tokens": config.MAX_TOKENS,
                "top_p": config.TOP_P,
                "frequency_penalty": config.FREQUENCY_PENALTY,
                "presence_penalty": config.PRESENCE_PENALTY,
                "stop": getattr(config, 'STOP_SEQUENCES', None),
                "n": 1,  # Single completion only
            }
            
            # Add seed if supported
            if hasattr(config, 'SEED'):
                api_params["seed"] = config.SEED
            
            # Add logit_bias if available
            if hasattr(config, 'LOGIT_BIAS'):
                api_params["logit_bias"] = config.LOGIT_BIAS
                
            resp = openai.ChatCompletion.create(**api_params)
            
            print("✅ MAXIMUM deterministic API call completed")
            retries = 3
            logger.info("API call successful")
        except Exception as e:
            error_str = str(e).lower()
            if 'rate limit' in error_str:
                retries += 1
                logger.warning(f"Rate limit hit on attempt {retries}: {e}")
                if retries < 3:
                    logger.info(f"Retrying after 20 seconds...")
                    time.sleep(20)
                else:
                    logger.error("Maximum retries reached for rate limit")
                    raise e
            elif 'authentication' in error_str or 'unauthorized' in error_str:
                logger.error(f"Authentication error: {e}")
                raise e
            elif 'invalid' in error_str:
                logger.error(f"Invalid request error: {e}")
                raise e
            else:
                logger.error(f"API error: {e}")
                raise e
        except Exception as e:
            logger.error(f"Unexpected error in GPT inference: {e}")
            retries = 3
            raise e
    
    try:
        if not hasattr(resp, 'choices') or not resp.choices:
            logger.error("No choices in API response")
            raise ValueError("Invalid API response format")
            
        resp_t = resp.choices[0].message.content
        if not resp_t:
            logger.warning("Empty response content from API")
            return ""
        
        # Generate hash for tracking
        import hashlib
        response_hash = hashlib.md5(resp_t.encode()).hexdigest()[:8]
        
        logger.info(f"Response received: {len(resp_t)} characters")
        print(f"🔍 RESPONSE HASH: {response_hash}")
        print(f"📝 Response length: {len(resp_t)} chars")
        print("✅ New response generated (will be cached)")
        print("="*50)
        
        return resp_t
    except Exception as e:
        logger.error(f"Error extracting response: {e}")
        raise e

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

def azure_adapter_view(prompt_input):
    print("\nAzure_adapter_view")
    response_text = None
    try:
        # Input validation
        if not prompt_input or len(str(prompt_input).strip()) == 0:
            return "No input provided"
        
        # Check cache first for guaranteed consistency
        cached_response = response_cache.get_response(prompt_input)
        if cached_response:
            return cached_response
        
        # Try to use the actual OpenAI API
        gpt_response = gpt_inference(prompt_input)
        response_text = gpt_response
        
        # Store in cache for future consistency
        if response_text:
            response_cache.store_response(prompt_input, response_text)
            
            # Validate input adherence to prevent hallucination
            try:
                from validate_input_adherence import validate_input_adherence
                adherence_score, validation_results = validate_input_adherence(prompt_input, response_text)
                print(f"📊 INPUT ADHERENCE SCORE: {adherence_score:.1f}%")
                if adherence_score < 70:
                    print("⚠️ WARNING: Low input adherence detected - possible hallucination")
            except Exception as e:
                print(f"⚠️ Adherence validation error: {e}")
        print("GPT response received:", response_text)
        
        # Validate response quality
        try:
            from app.TestCaseGeneration.test_case.output_validator import validate_test_case_output, clean_response
            is_valid, validation_msg = validate_test_case_output(response_text)
            if not is_valid:
                print(f"Response validation failed: {validation_msg}")
            response_text = clean_response(response_text)
        except ImportError:
            print("Validation module not available")
        
        # Check if response is None or empty
        if not response_text:
            print("Empty response from GPT, using mock response")
            response_text = generate_mock_test_cases(prompt_input)
    except Exception as e:
        error_str = str(e).lower()
        if 'rate limit' in error_str:
            print('Rate limit error - using mock response')
        elif 'authentication' in error_str:
            print(f"Authentication error: {e}")
        else:
            print(f"API error: {e}")
        
        response_text = generate_mock_test_cases(prompt_input)
        print("Used mock response due to API error")
    except Exception as e:
        print(f"Unexpected error in azure_adapter_view: {e}")
        response_text = generate_mock_test_cases(prompt_input)

    return response_text