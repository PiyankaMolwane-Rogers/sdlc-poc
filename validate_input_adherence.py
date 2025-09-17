#!/usr/bin/env python3
"""
Input Adherence Validation Script
Validates that generated test cases are 100% based on input content and not hallucinated
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def validate_input_adherence(input_content, generated_output):
    """
    Validate that generated test cases are based on actual input content
    """
    print("🔍 INPUT ADHERENCE VALIDATION")
    print("="*60)
    
    # Extract key terms from input
    input_lower = input_content.lower()
    output_lower = generated_output.lower()
    
    # Key validation checks
    validation_results = {}
    
    # 1. Check for Open Banking specific terms
    open_banking_terms = [
        'open banking', 'psd2', 'accounts v3.1', 'transactions v3.1',
        'api gateway', 'oauth', 'hmac', 'third party', 'developer portal',
        'json', 'rest', 'soap', 'encryption', 'authentication'
    ]
    
    print("📋 OPEN BANKING TERMS VALIDATION:")
    for term in open_banking_terms:
        if term in input_lower:
            if term in output_lower:
                print(f"   ✅ '{term}' - Found in input and correctly used in output")
                validation_results[f"term_{term}"] = True
            else:
                print(f"   ❌ '{term}' - Found in input but MISSING from output")
                validation_results[f"term_{term}"] = False
    
    # 2. Check for specific URLs mentioned in input
    urls_in_input = [
        'openbanking.atlassian.net/wiki/spaces/DZ/pages/937623627/Accounts+v3.1',
        'openbanking.atlassian.net/wiki/spaces/DZ/pages/937558098/Transactions+v3.1'
    ]
    
    print("\n🔗 URL REFERENCE VALIDATION:")
    for url in urls_in_input:
        if url in input_content:
            if 'accounts v3.1' in output_lower or 'transactions v3.1' in output_lower:
                print(f"   ✅ URL content referenced correctly in test cases")
                validation_results["url_reference"] = True
            else:
                print(f"   ❌ URL mentioned in input but content not referenced in output")
                validation_results["url_reference"] = False
    
    # 3. Check for system components mentioned in input
    system_components = [
        'api gateway', 'backend systems', 'adapter', 'adaptor',
        'developer portal', 'authentication server', 'database'
    ]
    
    print("\n🏗️ SYSTEM COMPONENTS VALIDATION:")
    for component in system_components:
        if component in input_lower:
            if component in output_lower:
                print(f"   ✅ '{component}' - Correctly referenced from input")
                validation_results[f"component_{component}"] = True
            else:
                print(f"   ❌ '{component}' - In input but missing from output")
                validation_results[f"component_{component}"] = False
    
    # 4. Check for generic/hallucinated content
    generic_indicators = [
        'example api', 'sample request', 'placeholder', 'generic test',
        'basic validation', 'simple test case', 'standard api test'
    ]
    
    print("\n🚫 HALLUCINATION DETECTION:")
    hallucination_detected = False
    for indicator in generic_indicators:
        if indicator in output_lower:
            print(f"   ⚠️ Potential hallucination detected: '{indicator}'")
            hallucination_detected = True
    
    if not hallucination_detected:
        print("   ✅ No generic/hallucinated content detected")
    
    validation_results["no_hallucination"] = not hallucination_detected
    
    # 5. Check for specific technical requirements
    technical_requirements = [
        'oauth/hmac authentication', 'json format', 'encryption',
        'orchestration', 'aggregation', 'protocol translation'
    ]
    
    print("\n⚙️ TECHNICAL REQUIREMENTS VALIDATION:")
    for req in technical_requirements:
        if req in input_lower:
            if any(word in output_lower for word in req.split()):
                print(f"   ✅ '{req}' - Technical requirement addressed")
                validation_results[f"tech_{req}"] = True
            else:
                print(f"   ❌ '{req}' - Required but not addressed in output")
                validation_results[f"tech_{req}"] = False
    
    # Calculate overall score
    total_checks = len(validation_results)
    passed_checks = sum(validation_results.values())
    adherence_score = (passed_checks / total_checks) * 100 if total_checks > 0 else 0
    
    print("\n" + "="*60)
    print("📊 INPUT ADHERENCE SCORE:")
    print(f"   Passed: {passed_checks}/{total_checks} checks")
    print(f"   Score: {adherence_score:.1f}%")
    
    if adherence_score >= 90:
        print("   🎯 EXCELLENT: High input adherence")
    elif adherence_score >= 70:
        print("   ✅ GOOD: Acceptable input adherence")
    elif adherence_score >= 50:
        print("   ⚠️ MODERATE: Some hallucination detected")
    else:
        print("   ❌ POOR: Significant hallucination detected")
    
    print("="*60)
    
    return adherence_score, validation_results

if __name__ == "__main__":
    # Example usage
    sample_input = """
    Open Banking API for account information and transaction information using PSD2.
    API Gateway, OAuth/HMAC authentication, JSON format, developer portal.
    """
    
    sample_output = """
    TC001_OpenBankingAPI: Validate Open Banking API for Account Information
    Steps: 1. Authenticate using OAuth/HMAC 2. Send JSON request to API Gateway
    """
    
    validate_input_adherence(sample_input, sample_output)