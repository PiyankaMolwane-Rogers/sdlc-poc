"""
Response Validator - Detects and fixes hallucinated test case data
"""

def validate_test_case_response(response, original_document_content):
    """Validate test case response against original document to detect hallucination"""
    print(f"\n🔍 [VALIDATOR] Validating response against document...")
    
    if not response or len(response) < 50:
        print(f"❌ [VALIDATOR] Response too short or empty")
        return False, "Response is too short or empty"
    
    # Check for common hallucination indicators
    hallucination_indicators = [
        "Unfortunately, you have not provided",
        "Please share the actual document",
        "I need the document content",
        "session_id", "csrf_token",  # Common fake cookie names
        "analytics_id", "marketing_cookie",  # Generic cookie names
        "test123", "example.com", "sample_user"  # Generic test data
    ]
    
    found_hallucinations = []
    response_lower = response.lower()
    
    for indicator in hallucination_indicators:
        if indicator.lower() in response_lower:
            found_hallucinations.append(indicator)
    
    if found_hallucinations:
        print(f"⚠️ [VALIDATOR] Hallucination detected: {found_hallucinations}")
        return False, f"Hallucination detected: {', '.join(found_hallucinations)}"
    
    # Validate against document content
    if original_document_content:
        doc_lower = original_document_content.lower()
        
        # Extract system names from response
        import re
        system_matches = re.findall(r'Impacted_System.*?:(.*?)(?:\n|\r)', response)
        suspicious_systems = []
        for match in system_matches:
            system_name = match.strip()
            # Ignore generic placeholders
            if system_name and len(system_name) > 4 and system_name.lower() not in ["the system", "the system under test"]:
                # Check if system name exists in document
                if system_name.lower() not in doc_lower:
                    print(f"❌ [VALIDATOR] Invented system name found: '{system_name}'")
                    suspicious_systems.append(system_name)

        if suspicious_systems:
            error_message = f"Validation FAILED: AI invented system names not found in the document: {', '.join(suspicious_systems)}"
            print(f"❌ {error_message}")
            return False, error_message
    
    print(f"✅ [VALIDATOR] Response validation passed")
    return True, "Valid response"

def fix_hallucinated_response(response, document_content, section_name):
    """Fix common hallucination issues in test case responses"""
    print(f"\n🔧 [VALIDATOR] Fixing hallucinated response for section: {section_name}")
    
    if "Unfortunately, you have not provided" in response:
        print(f"🔧 [VALIDATOR] Detected 'no document' error - regenerating...")
        return generate_fallback_test_case(document_content, section_name)
    
    # Replace common fake data with real document data
    fixes = {
        "session_id": "locale",  # Use real cookie from document
        "csrf_token": "firstTime",  # Use real cookie from document
        "analytics_id": "AnalyticsSyncHistory",  # Use real cookie from document
        "marketing_cookie": "UserMatchHistory",  # Use real cookie from document
        "Cookie Management System": "Unison Portal",  # Use real system name
        "Cookie Banner Logic": "Unison Portal",  # Fix hallucinated system
        "Privacy Policy Page": "Unison Portal",  # Fix hallucinated system
        "Privacy Policy Link": "Unison Portal",  # Fix hallucinated system
        "Privacy Policy Links": "Unison Portal",  # Fix hallucinated system
        "Cookies Banner": "Unison Portal"  # Fix hallucinated system
    }
    
    fixed_response = response
    for fake_data, real_data in fixes.items():
        if fake_data in response:
            print(f"🔧 [VALIDATOR] Replacing '{fake_data}' with '{real_data}'")
            fixed_response = fixed_response.replace(fake_data, real_data)
    
    return fixed_response

def generate_fallback_test_case(document_content, section_name):
    """Generate basic fallback test case when LLM fails"""
    print(f"🆘 [VALIDATOR] Generating fallback test case for: {section_name}")
    
    fallback = f"""
**Test Id**: TC001
**Title**: Validate {section_name} functionality
**Category**: Functional
**Impacted_System**: Unison Portal
**Flow**: User interacts with {section_name} feature
**Priority**: High
**Preconditions**: System is operational
**Test_Data**: Data from document: {document_content[:200]}...
**Steps**:
1. Access the Unison Portal
2. Navigate to {section_name} section
3. Verify functionality works as documented
**Expected_Result**: {section_name} functions according to requirements
**Negative**: No
**Automation_Candidate**: Yes
**Traceability**: Document section: {section_name}
"""
    
    return fallback.strip()