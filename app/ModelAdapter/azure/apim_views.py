import requests
import time
import app.config as config
from app.utils.response_cache import response_cache

def apim_gpt_inference(input_prompt, max_tokens=4000, temperature=0.1, top_p=0.8, system_msg=None):
    """Secure OpenAI inference through APIM"""
    
    if not input_prompt or len(input_prompt.strip()) == 0:
        raise ValueError("Empty input prompt")
    
    print(f"\n📝 APIM INPUT: Received prompt with {len(input_prompt)} characters")
    
    # Get APIM config from Key Vault via CONFIG
    apim_config = config.CONFIG.get('APIM', {})
    subscription_key = apim_config.get('SUBSCRIPTION_KEY')
    apim_endpoint = apim_config.get('ENDPOINT')
    deployment_id = apim_config.get('DEPLOYMENT_ID', 'gpt-35-turbo')
    
    print(f"🔑 APIM CONFIG SOURCE: All credentials loaded from Key Vault")
    
    print(f"🔧 APIM CONFIG: endpoint={apim_endpoint}, deployment={deployment_id}")
    print(f"🎛️ AI PARAMETERS: temp={temperature}, top_p={top_p}, max_tokens={max_tokens}")
    
    # Use custom system message if provided, otherwise use default
    system_text = system_msg if system_msg else "You are an AI assistant that helps people find information."
    
    # Limit prompt size
    if len(input_prompt) > 50000:
        print(f"⚠️ TRUNCATING: Prompt too long ({len(input_prompt)} chars), truncating to 50,000")
        input_prompt = input_prompt[:50000] + "...[truncated]"
    
    print(f"🔧 APIM CONFIG DEBUG (Key Vault):")
    print(f"   Endpoint: {apim_endpoint}")
    print(f"   Deployment: {deployment_id}")
    print(f"   Subscription Key: {'[PRESENT FROM KEY VAULT]' if subscription_key else '[MISSING FROM KEY VAULT]'}")
    print(f"   System Message: {system_text[:100]}..." if len(system_text) > 100 else f"   System Message: {system_text}")
    
    if not subscription_key or not apim_endpoint:
        print(f"❌ APIM CONFIG ERROR: subscription_key={bool(subscription_key)}, endpoint={bool(apim_endpoint)}")
        raise ValueError("APIM configuration missing from Key Vault: SUBSCRIPTION_KEY or ENDPOINT")
    
    headers = {
        'apim-subscription-key': subscription_key,
        'Content-Type': 'application/json'
    }
    
    messages = [
        {
            "role": "system",
            "content": [
                {
                    "type": "text",
                    "text": system_text
                }
            ]
        },
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": input_prompt
                }
            ]
        }
    ]
    
    # DEBUG: Print the exact prompt being sent to APIM
    print("\n" + "="*80)
    print("🔍 APIM PROMPT DEBUG - EXACT PROMPT BEING SENT:")
    print("="*80)
    print(f"SYSTEM MESSAGE: {messages[0]['content']}")
    print("\nUSER PROMPT (First 1000 chars):")
    print(input_prompt[:1000] + "..." if len(input_prompt) > 1000 else input_prompt)
    print("\nUSER PROMPT (Last 500 chars):")
    print("..." + input_prompt[-500:] if len(input_prompt) > 500 else input_prompt)
    print(f"\nTOTAL PROMPT LENGTH: {len(input_prompt)} characters")
    print("="*80)
    
    payload = {
        'messages': messages,
        'temperature': temperature,
        'top_p': top_p,
        'max_tokens': max_tokens
    }
    
    # Construct the correct APIM URL with API version
    api_path = apim_config.get('API_PATH', '/deployments/{deployment-id}/chat/completions')
    api_path = api_path.replace('{deployment-id}', deployment_id)
    url = f"{apim_endpoint}{api_path}?api-version=2024-02-15-preview"
    
    retries = 0
    while retries < 3:
        try:
            print(f"\n🚀 APIM CALL TO: {url}")
            print(f"🔧 DEPLOYMENT ID: {deployment_id}")
            print(f"🔧 API PATH: {api_path}")
            print(f"📊 PAYLOAD CONFIG: temp={payload['temperature']}, max_tokens={payload['max_tokens']}, top_p={payload['top_p']}")
            
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=180
            )
            
            response.raise_for_status()
            result = response.json()
            
            if result.get('choices') and result['choices'][0].get('message'):
                apim_response = result['choices'][0]['message']['content']
                
                # DEBUG: Print the exact response from APIM
                print("\n" + "="*80)
                print("📤 APIM RESPONSE DEBUG - EXACT RESPONSE RECEIVED:")
                print("="*80)
                print(f"RESPONSE LENGTH: {len(apim_response)} characters")
                print("\nRESPONSE (First 1000 chars):")
                print(apim_response[:1000] + "..." if len(apim_response) > 1000 else apim_response)
                print("\nRESPONSE (Last 500 chars):")
                print("..." + apim_response[-500:] if len(apim_response) > 500 else apim_response)
                print("="*80)
                
                return apim_response
            else:
                raise ValueError("Empty response from APIM")
                
        except requests.exceptions.RequestException as e:
            if response.status_code == 429:  # Rate limit
                retries += 1
                if retries < 3:
                    print(f"⏳ Rate limit hit, retrying in 20 seconds... (attempt {retries}/3)")
                    print(f"🔧 Response status: {response.status_code}")
                    print(f"🔧 Response headers: {dict(response.headers)}")
                    time.sleep(20)
                else:
                    raise e
            else:
                print(f"❌ APIM REQUEST FAILED:")
                print(f"   Status Code: {getattr(response, 'status_code', 'Unknown')}")
                print(f"   Response Text: {getattr(response, 'text', 'No response text')}")
                print(f"   Error: {e}")
                raise e
    
    raise Exception("Failed to get response from APIM after retries")

def apim_adapter_view(prompt_input):
    """Main APIM adapter with caching"""
    print(f"\n🚀 [APIM_ADAPTER] apim_adapter_view() CALLED")
    print(f"📏 [APIM_ADAPTER] Input prompt length: {len(prompt_input)} chars")
    
    # Check cache first
    print(f"💾 [APIM_ADAPTER] Checking cache...")
    cached_response = response_cache.get_response(prompt_input)
    if cached_response:
        print(f"✅ [APIM_ADAPTER] CACHE HIT: Using cached response ({len(cached_response)} chars)")
        return cached_response
    print(f"🔄 [APIM_ADAPTER] CACHE MISS: Making new API call")
    
    # Call APIM - let errors propagate
    print(f"📞 [APIM_ADAPTER] Calling apim_gpt_inference()...")
    response = apim_gpt_inference(prompt_input)
    print(f"✅ [APIM_ADAPTER] apim_gpt_inference() completed")
    print(f"📊 [APIM_ADAPTER] Response length: {len(response) if response else 0} chars")
    
    # Store in cache
    if response:
        print(f"💾 [APIM_ADAPTER] Storing response in cache...")
        response_cache.store_response(prompt_input, response)
        print(f"✅ [APIM_ADAPTER] Response cached successfully")
    
    print(f"📤 [APIM_ADAPTER] Returning response")
    return response