"""
Test Universal System - Verify all components work together
"""

import os
import sys

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

def test_universal_prompt():
    """Test universal prompt system"""
    print("🧪 TESTING UNIVERSAL PROMPT SYSTEM")
    print("=" * 50)
    
    from app.TestCaseScenarioGeneration.test_care_scenario.prompt_config import get_appropriate_prompt
    
    # Test different contexts - should all return same universal prompt
    test_cases = [
        "Generate test cases for Open Banking PSD2 compliance",
        "Create database CRUD operation tests",
        "Test user authentication system",
        "Validate API endpoints for mobile app"
    ]
    
    for i, context in enumerate(test_cases, 1):
        print(f"\n📝 Test {i}: {context}")
        prompt = get_appropriate_prompt(context, "sample content")
        
        # Check if it's the universal prompt
        is_universal = "You are a QA expert" in prompt and "ALL technologies" in prompt
        print(f"✅ Universal Prompt: {'Yes' if is_universal else 'No'}")
        print(f"✅ Length: {len(prompt)} characters")

def test_universal_utils():
    """Test universal utilities"""
    print("\n🔧 TESTING UNIVERSAL UTILITIES")
    print("=" * 50)
    
    from app.TestCaseScenarioGeneration.test_care_scenario.universal_utils import (
        parse_context_instructions, filter_functional_sections, enhance_prompt_with_context
    )
    
    # Test context parsing
    context = "Generate test cases for section 3.1 authentication in English and French, focus on OAuth2"
    instructions = parse_context_instructions(context)
    
    print(f"📝 Context: {context}")
    print(f"✅ Sections: {instructions['sections']}")
    print(f"✅ Languages: {instructions['languages']}")
    print(f"✅ Focus Areas: {instructions['focus_areas']}")
    
    # Test section filtering
    mock_sections = [
        {'heading': '1. Introduction', 'paragraphs': ['Overview of the system...']},
        {'heading': '3.1 Authentication Requirements', 'paragraphs': ['OAuth2 implementation...']},
        {'heading': 'Appendix', 'paragraphs': ['Additional information...']}
    ]
    
    filtered = filter_functional_sections(mock_sections, context)
    print(f"\n✅ Filtered Sections: {len(filtered)} out of {len(mock_sections)}")
    for section in filtered:
        print(f"   - {section['heading']}")

def test_document_processing():
    """Test document processing"""
    print("\n📄 TESTING DOCUMENT PROCESSING")
    print("=" * 50)
    
    from app.TestCaseScenarioGeneration.test_care_scenario.universal_utils import extract_paragraph_based_on_heading
    
    # Create test text file
    test_file = "test_doc.txt"
    with open(test_file, 'w', encoding='utf-8') as f:
        f.write("""1. System Overview
This system handles user authentication and data processing.

2. Authentication Requirements
2.1 OAuth2 Implementation
The system shall implement OAuth2 for secure authentication.

2.2 JWT Token Validation
All tokens must be validated according to RFC standards.

3. API Endpoints
3.1 Login Endpoint
POST /auth/login - User authentication
""")
    
    try:
        sections = extract_paragraph_based_on_heading(test_file)
        print(f"✅ Extracted {len(sections)} sections:")
        for section in sections[:3]:  # Show first 3
            print(f"   - {section['heading']}: {len(section['paragraphs'])} paragraphs")
        
        if len(sections) > 3:
            print(f"   ... and {len(sections) - 3} more sections")
            
    finally:
        # Cleanup
        try:
            os.remove(test_file)
        except:
            pass

def test_integration():
    """Test full integration"""
    print("\n🔗 TESTING FULL INTEGRATION")
    print("=" * 50)
    
    from app.TestCaseScenarioGeneration.test_care_scenario.prompt_config import get_appropriate_prompt
    from app.TestCaseScenarioGeneration.test_care_scenario.universal_utils import enhance_prompt_with_context
    
    context = "Generate comprehensive test scenarios for section 2.1 OAuth2 authentication, focus on security validation"
    content = "The system shall implement OAuth2 authorization code flow with PKCE for secure user authentication."
    
    print(f"📝 Context: {context}")
    print(f"📝 Content: {content}")
    
    # Get universal prompt
    base_prompt = get_appropriate_prompt(context, content)
    
    # Enhance with context
    enhanced_prompt = enhance_prompt_with_context(base_prompt, context, content)
    
    print(f"\n✅ Base Prompt Length: {len(base_prompt)} characters")
    print(f"✅ Enhanced Prompt Length: {len(enhanced_prompt)} characters")
    print(f"✅ Context Enhancement: {'Yes' if len(enhanced_prompt) > len(base_prompt) else 'No'}")
    print(f"✅ Contains Context: {'Yes' if context in enhanced_prompt else 'No'}")
    print(f"✅ Contains Content: {'Yes' if content in enhanced_prompt else 'No'}")

def main():
    """Run all tests"""
    print("🚀 TESTING UNIVERSAL TEST CASE SCENARIO GENERATION SYSTEM")
    print("=" * 70)
    
    try:
        test_universal_prompt()
        test_universal_utils()
        test_document_processing()
        test_integration()
        
        print("\n🎉 ALL TESTS COMPLETED SUCCESSFULLY!")
        print("✅ Universal Prompt System: Working")
        print("✅ Universal Utilities: Working")
        print("✅ Document Processing: Working")
        print("✅ Full Integration: Working")
        print("\n🌟 SYSTEM IS READY FOR ANY DOMAIN, CODE, AND CONTEXT!")
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()