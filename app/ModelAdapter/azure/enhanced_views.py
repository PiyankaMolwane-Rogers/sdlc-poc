"""
Enhanced Azure Adapter with Parameter Tracking and Detailed Output Focus
"""

import os
import logging
import app.config as config
from app.utils.enhanced_cache import enhanced_cache
from app.utils.enterprise_smart_cache import enterprise_cache
import time
from datetime import datetime


logger = logging.getLogger(__name__)

def enhanced_gpt_inference(input_prompt, force_detailed=True, custom_params=None):
    """Enhanced GPT inference with parameter tracking and detailed output focus"""
    print(f"\n🤖 [ENHANCED_GPT] enhanced_gpt_inference() called")
    print(f"   Input prompt length: {len(input_prompt)} chars")
    print(f"   Force detailed: {force_detailed}")
    print(f"   Custom params: {custom_params}")
    
    if not input_prompt or len(input_prompt.strip()) == 0:
        print(f"   ❌ ERROR: Empty input prompt")
        raise ValueError("Empty input prompt")
    
    # Limit prompt size
    original_length = len(input_prompt)
    if len(input_prompt) > 50000:
        input_prompt = input_prompt[:50000] + "...[truncated]"
        print(f"   ⚠️ Prompt truncated from {original_length} to {len(input_prompt)} chars")
    
    # Enhanced parameters for detailed output
    apim_config = config.CONFIG.get('APIM', {})
    print(f"   APIM config loaded: {list(apim_config.keys())}")
    
    # Default detailed parameters
    detailed_params = {
        "engine": apim_config.get('DEPLOYMENT', 'gpt-4o'),
        "temperature": 0.1,  # Slightly higher for more detailed responses
        "max_tokens": 12000,  # Increased for detailed output
        "top_p": 0.2,  # Slightly higher for more variety in detailed responses
        "frequency_penalty": 0.1,  # Encourage detailed descriptions
        "presence_penalty": 0.1,  # Encourage comprehensive coverage
        "stop": None,  # Allow full detailed responses
        "n": 1,
        "seed": 42
    }
    
    # Override with custom parameters if provided
    if custom_params:
        detailed_params.update(custom_params)
    
    logger.info(f"Enhanced inference with detailed params: {detailed_params}")
    
    # Check enhanced cache with parameters
    print(f"   Checking enhanced cache...")
    cached_response = enhanced_cache.get_response(input_prompt, detailed_params)
    if cached_response:
        print(f"   🎯 Cache hit! Returning cached response ({len(cached_response)} chars)")
        return cached_response
    
    print(f"   🔍 Cache miss, proceeding with API call")
    
    # Add detailed output instruction to prompt
    if force_detailed:
        print(f"   Adding detailed instruction to prompt")
        detailed_instruction = """
🚨 CRITICAL INSTRUCTION: Generate EXTREMELY DETAILED, SPECIFIC test cases. 
- NO high-level generic content
- INCLUDE exact values, parameters, and technical specifications
- REFERENCE specific document content
- PROVIDE step-by-step granular details
- USE precise technical terminology from the input document

"""
        original_prompt_length = len(input_prompt)
        input_prompt = detailed_instruction + input_prompt
        print(f"   Prompt enhanced from {original_prompt_length} to {len(input_prompt)} chars")
    
    messages_prompt = [
        {"role": "system", "content": "You are a senior test engineer with 15+ years experience. Generate extremely detailed, specific test cases with precise technical specifications. Never provide high-level or generic content."},
        {"role": "user", "content": input_prompt}
    ]
    
    retries = 0
    while retries < 3:
        try:
            logger.info(f"Attempt {retries + 1} with enhanced detailed parameters")
            
            print(f"   🚀 Making OpenAI API call (attempt {retries + 1})")
            print(f"   API params: {detailed_params}")
            
            # Check if APIM is configured
            apim_base = apim_config.get('BASE_URL')
            apim_key = apim_config.get('SUBSCRIPTION_KEY')
            
            # Use APIM instead of direct OpenAI
            from app.ModelAdapter.azure.apim_views import apim_gpt_inference
            
            print(f"🔄 Enhanced APIM call")
            
            # Convert messages to single prompt for APIM
            combined_prompt = messages_prompt[1]['content']  # User message
            
            resp_t = apim_gpt_inference(combined_prompt)
            
            print(f"   ✅ APIM call successful")
            
            if not resp_t:
                logger.warning("Empty response content from APIM")
                return ""
            
            # Store in enhanced cache with parameters
            print(f"   Storing response in enhanced cache...")
            enhanced_cache.store_response(input_prompt, resp_t, detailed_params)
            
            logger.info(f"Enhanced detailed response generated: {len(resp_t)} characters")
            print(f"   ✅ Response generated successfully: {len(resp_t)} chars")
            return resp_t
            
        except Exception as e:
            error_str = str(e).lower()
            if 'rate limit' in error_str:
                retries += 1
                if retries < 3:
                    time.sleep(20)
                else:
                    raise e
            else:
                raise e
    
    return None

def enhanced_azure_adapter_view(prompt_input, version_type="hld", force_detailed=True, context="", document_content="", metadata=None):
    """Enhanced adapter with smart caching and detailed output focus"""
    print(f"\n🔧 [ENHANCED_ADAPTER] enhanced_azure_adapter_view() called")
    print(f"   Version type: {version_type}")
    print(f"   Force detailed: {force_detailed}")
    print(f"   Input length: {len(str(prompt_input))} chars")
    print(f"   Context length: {len(context)} chars")
    
    try:
        if not prompt_input or len(str(prompt_input).strip()) == 0:
            print(f"   ❌ ERROR: No input provided")
            return "No input provided"
        
        # Prepare metadata for caching
        if metadata is None:
            metadata = {
                'version_type': version_type,
                'force_detailed': force_detailed,
                'timestamp': datetime.now().isoformat()
            }
        
        # Enhanced parameters for detailed output
        apim_config = config.CONFIG.get('APIM', {})
        detailed_params = {
            "engine": apim_config.get('DEPLOYMENT', 'gpt-4o'),
            "temperature": 0.1,
            "max_tokens": 12000,
            "top_p": 0.2,
            "frequency_penalty": 0.1,
            "presence_penalty": 0.1,
            "stop": None,
            "n": 1,
            "seed": 42
        }
        
        # Use smart cache with context awareness
        def generate_response():
            print(f"   🔄 Generating new response with enhanced_gpt_inference...")
            return enhanced_gpt_inference(prompt_input, force_detailed=force_detailed, custom_params=detailed_params)
        
        # Get response from smart cache or generate new
        response_text = enterprise_cache.get_or_generate(
            document_content=document_content or prompt_input,
            context=context,
            llm_params=detailed_params,
            metadata=metadata,
            generator_func=generate_response
        )
        
        if not response_text:
            logger.warning("Empty response from smart cache or inference")
            return "No response generated"
        
        # Validate response quality for detailed content
        if force_detailed:
            print(f"   Calculating detail score...")
            detail_score = calculate_detail_score(response_text)
            print(f"   📊 Response detail score: {detail_score}/100")
            logger.info(f"Response detail score: {detail_score}/100")
            
            if detail_score < 60:
                print(f"   ⚠️ Low detail score ({detail_score}), regenerating with enhanced prompt...")
                logger.warning("Response lacks sufficient detail, regenerating...")
                # Try once more with stronger detailed instruction
                enhanced_prompt = f"""
🚨 PREVIOUS RESPONSE WAS TOO HIGH-LEVEL. REGENERATE WITH EXTREME DETAIL:
- Include EXACT technical specifications
- Use SPECIFIC values and parameters
- Reference ACTUAL document content
- Provide GRANULAR step-by-step details

{prompt_input}
"""
                print(f"   Regenerating with enhanced prompt ({len(enhanced_prompt)} chars)...")
                response_text = enhanced_gpt_inference(enhanced_prompt, force_detailed=True)
                new_detail_score = calculate_detail_score(response_text)
                print(f"   🔄 New detail score after regeneration: {new_detail_score}/100")
            else:
                print(f"   ✅ Detail score acceptable ({detail_score}/100)")
        
        print(f"   ✅ Enhanced adapter completed successfully")
        print(f"   Final response length: {len(response_text)} chars")
        return response_text
        
    except Exception as e:
        print(f"   ❌ ERROR in enhanced_azure_adapter_view: {type(e).__name__}: {str(e)}")
        logger.error(f"Enhanced adapter error: {e}")
        return f"Error in enhanced processing: {str(e)}"

def calculate_detail_score(response_text: str) -> int:
    """Calculate how detailed the response is (0-100)"""
    print(f"\n📊 [DETAIL_SCORER] calculate_detail_score() called")
    print(f"   Response length: {len(response_text)} chars")
    
    if not response_text:
        print(f"   ❌ Empty response, score: 0")
        return 0
    
    score = 0
    text_lower = response_text.lower()
    print(f"   Analyzing response content...")
    
    # Positive indicators (detailed content)
    detailed_indicators = [
        'specific', 'exact', 'precise', 'detailed', 'step-by-step',
        'http', 'api', 'endpoint', 'parameter', 'value', 'format',
        'database', 'table', 'field', 'record', 'query',
        'response code', 'status code', 'error message', 'validation',
        'authentication', 'authorization', 'token', 'session',
        'url', 'json', 'xml', 'csv', 'data type', 'business rule'
    ]
    
    # Negative indicators (high-level content)
    generic_indicators = [
        'verify functionality', 'test the system', 'check if',
        'ensure that', 'validate the', 'confirm the',
        'generic', 'standard', 'typical', 'usual', 'common'
    ]
    
    # Count detailed indicators
    detailed_count = 0
    for indicator in detailed_indicators:
        count = text_lower.count(indicator)
        if count > 0:
            detailed_count += count
            score += count * 2
    print(f"   Detailed indicators found: {detailed_count} (score +{detailed_count * 2})")
    
    # Penalize generic indicators
    generic_count = 0
    for indicator in generic_indicators:
        count = text_lower.count(indicator)
        if count > 0:
            generic_count += count
            score -= count * 5
    print(f"   Generic indicators found: {generic_count} (score -{generic_count * 5})")
    
    # Bonus for technical specifications
    tech_specs = ['200', '400', '500', 'post', 'get', 'put', 'delete']
    tech_found = [tech for tech in tech_specs if tech in text_lower]
    if tech_found:
        score += 10
        print(f"   Technical specs found: {tech_found} (score +10)")
    
    # Bonus for specific data formats
    format_chars = ['@', '.com', '{', '}', '[', ']', '=']
    format_found = [fmt for fmt in format_chars if fmt in text_lower]
    if format_found:
        score += 5
        print(f"   Data formats found: {format_found} (score +5)")
    
    final_score = max(0, min(100, score))
    print(f"   📊 Final detail score: {final_score}/100")
    return final_score