"""
CLIENT DEMONSTRATION: Three Parameter Scenarios for AI Response Generation
Shows how different OpenAI parameters affect response quality, length, and style
"""

from .apim_views import apim_adapter_view
import time

def demonstrate_parameter_scenarios():
    """
    Demonstrate three different parameter scenarios to show client the impact
    """
    
    # Sample prompt for consistent testing
    test_prompt = """
    Analyze this API error handling requirement and generate test cases:
    
    "The system must validate user authentication tokens. If token is invalid, 
    return HTTP 401 with error message 'Invalid authentication token'. 
    If token is expired, return HTTP 401 with error message 'Token has expired'. 
    If token is missing, return HTTP 400 with error message 'Authentication token required'."
    
    Generate comprehensive test cases for this requirement.
    """
    
    print("=" * 100)
    print("🎯 CLIENT DEMONSTRATION: AI Parameter Impact Analysis")
    print("=" * 100)
    print(f"📝 Test Prompt: {test_prompt[:100]}...")
    print("\n" + "=" * 100)
    
    scenarios = [
        {
            "name": "SCENARIO 1: MAXIMUM DETAIL & PRECISION",
            "key": "scenario1_detailed",
            "description": "Ultra-detailed, comprehensive, consistent responses",
            "parameters": {
                "temperature": 0.1,
                "max_tokens": 12000,
                "top_p": 0.2,
                "frequency_penalty": 0.1,
                "presence_penalty": 0.1,
                "seed": 42
            }
        },
        {
            "name": "SCENARIO 2: MODERATE DETAIL (Core Parameters)",
            "key": "scenario2_moderate", 
            "description": "Detailed responses with essential parameters only",
            "parameters": {
                "temperature": 0.1,
                "max_tokens": 12000,
                "top_p": 0.2
            }
        },
        {
            "name": "SCENARIO 3: CREATIVE & BRIEF",
            "key": "scenario3_creative",
            "description": "Creative, varied, concise responses",
            "parameters": {
                "temperature": 0.7,
                "max_tokens": 800,
                "top_p": 0.95
            }
        }
    ]
    
    results = {}
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n🚀 TESTING {scenario['name']}")
        print("=" * 80)
        print(f"📊 Parameters: {scenario['parameters']}")
        print(f"🎯 Expected: {scenario['description']}")
        print("-" * 80)
        
        start_time = time.time()
        
        try:
            # Call AI with specific scenario
            response = apim_adapter_view(test_prompt, scenario['key'])
            
            end_time = time.time()
            response_time = end_time - start_time
            
            # Analyze response characteristics
            word_count = len(response.split()) if response else 0
            char_count = len(response) if response else 0
            line_count = len(response.split('\n')) if response else 0
            
            results[scenario['key']] = {
                'response': response,
                'word_count': word_count,
                'char_count': char_count,
                'line_count': line_count,
                'response_time': response_time,
                'parameters': scenario['parameters']
            }
            
            print(f"✅ RESPONSE RECEIVED:")
            print(f"   📏 Length: {char_count} characters, {word_count} words, {line_count} lines")
            print(f"   ⏱️ Time: {response_time:.2f} seconds")
            print(f"   📄 Preview: {response[:200]}..." if response else "   ❌ No response")
            
        except Exception as e:
            print(f"❌ ERROR: {e}")
            results[scenario['key']] = {
                'error': str(e),
                'parameters': scenario['parameters']
            }
        
        print("-" * 80)
        if i < len(scenarios):
            print("⏳ Waiting 2 seconds before next scenario...")
            time.sleep(2)
    
    # Generate comparison report
    print("\n" + "=" * 100)
    print("📊 COMPREHENSIVE COMPARISON REPORT")
    print("=" * 100)
    
    comparison_table = []
    for scenario in scenarios:
        key = scenario['key']
        if key in results and 'response' in results[key]:
            result = results[key]
            comparison_table.append({
                'Scenario': scenario['name'],
                'Temperature': result['parameters']['temperature'],
                'Max Tokens': result['parameters']['max_tokens'],
                'Top P': result['parameters']['top_p'],
                'Response Length': f"{result['char_count']} chars",
                'Word Count': result['word_count'],
                'Response Time': f"{result['response_time']:.2f}s"
            })
    
    # Print comparison table
    if comparison_table:
        print(f"{'Scenario':<35} {'Temp':<6} {'Tokens':<8} {'Top_P':<6} {'Length':<12} {'Words':<8} {'Time':<8}")
        print("-" * 85)
        for row in comparison_table:
            print(f"{row['Scenario']:<35} {row['Temperature']:<6} {row['Max Tokens']:<8} {row['Top P']:<6} {row['Response Length']:<12} {row['Word Count']:<8} {row['Response Time']:<8}")
    
    # Detailed analysis
    print("\n📋 DETAILED ANALYSIS:")
    print("=" * 50)
    
    for scenario in scenarios:
        key = scenario['key']
        if key in results and 'response' in results[key]:
            result = results[key]
            print(f"\n🔍 {scenario['name']}:")
            print(f"   Parameters: {result['parameters']}")
            print(f"   Response Quality: {_analyze_response_quality(result['response'])}")
            print(f"   Content Structure: {_analyze_content_structure(result['response'])}")
            print(f"   Completeness: {_analyze_completeness(result['response'], result['parameters']['max_tokens'])}")
    
    return results

def _analyze_response_quality(response):
    """Analyze the quality characteristics of the response"""
    if not response:
        return "No response"
    
    # Check for structured content
    has_test_cases = "test case" in response.lower() or "tc" in response.lower()
    has_steps = "step" in response.lower() or "1." in response or "2." in response
    has_expected_results = "expected" in response.lower() or "result" in response.lower()
    
    quality_score = sum([has_test_cases, has_steps, has_expected_results])
    
    if quality_score >= 3:
        return "High (structured test cases with steps and results)"
    elif quality_score >= 2:
        return "Medium (some structure present)"
    else:
        return "Basic (minimal structure)"

def _analyze_content_structure(response):
    """Analyze the structural characteristics of the response"""
    if not response:
        return "No structure"
    
    lines = response.split('\n')
    non_empty_lines = [line for line in lines if line.strip()]
    
    # Check for formatting elements
    has_headers = any('**' in line or '#' in line for line in lines)
    has_lists = any(line.strip().startswith(('1.', '2.', '-', '*')) for line in lines)
    has_sections = len([line for line in lines if line.strip() and not line.startswith(' ')]) > 3
    
    structure_elements = []
    if has_headers: structure_elements.append("headers")
    if has_lists: structure_elements.append("lists")
    if has_sections: structure_elements.append("sections")
    
    return f"Well-structured ({', '.join(structure_elements)})" if structure_elements else "Basic formatting"

def _analyze_completeness(response, max_tokens):
    """Analyze if the response appears complete or truncated"""
    if not response:
        return "No response"
    
    # Estimate token usage (rough approximation: 1 token ≈ 4 characters)
    estimated_tokens = len(response) / 4
    token_usage_percent = (estimated_tokens / max_tokens) * 100
    
    # Check if response ends abruptly
    ends_properly = response.strip().endswith(('.', '!', '?', '```', '**'))
    
    if token_usage_percent > 90:
        return f"Likely truncated ({token_usage_percent:.1f}% of max tokens used)"
    elif token_usage_percent > 70:
        return f"Near complete ({token_usage_percent:.1f}% of max tokens used)"
    else:
        return f"Complete ({token_usage_percent:.1f}% of max tokens used)"

if __name__ == "__main__":
    # Run demonstration
    results = demonstrate_parameter_scenarios()
    print("\n🎯 Demonstration completed! Results available for client review.")