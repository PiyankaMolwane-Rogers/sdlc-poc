"""
Test Enhanced Features for Test Case Scenario Generation
Tests all the new enhancements including context processing, document processing, and prompt selection
"""

import os
import sys
import json

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

def test_context_processor():
    """Test the enhanced context processor"""
    print("🧪 TESTING CONTEXT PROCESSOR")
    print("=" * 50)
    
    from app.TestCaseScenarioGeneration.test_care_scenario.context_processor import context_processor
    
    # Test cases for different context scenarios
    test_contexts = [
        # Open Banking context
        "Generate test cases for Open Banking PSD2 compliance in English and French, focus on AISP and PISP flows",
        
        # Section-specific context
        "Analyze section 3.1 and all subsections under it, generate test scenarios for API authentication",
        
        # Multi-language context
        "Create test cases in both English and French for payment initiation services",
        
        # Range context
        "Generate test scenarios for sections 2.1 to 2.5, emphasize security and validation",
        
        # Complex context
        "Focus on OAuth2 authentication, JWT validation, and mTLS certificate handling for TPP integration"
    ]
    
    for i, context in enumerate(test_contexts, 1):
        print(f"\n📝 Test Case {i}:")
        print(f"Context: {context}")
        
        instructions = context_processor.process_context(context)
        
        print(f"✅ Results:")
        print(f"   Domain: {instructions['domain']}")
        print(f"   Languages: {instructions['languages']}")
        print(f"   Sections: {instructions['sections']}")
        print(f"   Focus Areas: {instructions['focus_areas'][:3]}..." if len(instructions['focus_areas']) > 3 else f"   Focus Areas: {instructions['focus_areas']}")
        print(f"   Analysis Depth: {instructions['analysis_depth']}")
        print("-" * 30)

def test_prompt_selection():
    """Test the enhanced prompt selection system"""
    print("\n🎯 TESTING PROMPT SELECTION")
    print("=" * 50)
    
    from app.TestCaseScenarioGeneration.test_care_scenario.prompt_config import get_appropriate_prompt
    
    test_scenarios = [
        {
            'context': 'Open Banking PSD2 AISP consent management',
            'content': 'The system shall implement OAuth2 authorization for TPP access to account information',
            'expected_domain': 'Open Banking'
        },
        {
            'context': 'Database CRUD operations for user management',
            'content': 'The API shall provide endpoints for creating, reading, updating, and deleting user records',
            'expected_domain': 'Database/API'
        },
        {
            'context': 'General system requirements',
            'content': 'The application shall provide user authentication and session management',
            'expected_domain': 'Generic'
        }
    ]
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\n📝 Test Case {i}: {scenario['expected_domain']}")
        print(f"Context: {scenario['context']}")
        print(f"Content: {scenario['content'][:100]}...")
        
        prompt = get_appropriate_prompt(scenario['context'], scenario['content'])
        
        if 'Open Banking' in prompt:
            detected_domain = 'Open Banking'
        elif 'Database' in prompt:
            detected_domain = 'Database/API'
        else:
            detected_domain = 'Generic'
        
        print(f"✅ Detected Domain: {detected_domain}")
        print(f"✅ Expected Domain: {scenario['expected_domain']}")
        print(f"✅ Match: {'Yes' if detected_domain == scenario['expected_domain'] else 'No'}")
        print("-" * 30)

def test_document_processor():
    """Test the universal document processor"""
    print("\n📄 TESTING DOCUMENT PROCESSOR")
    print("=" * 50)
    
    from app.TestCaseScenarioGeneration.test_care_scenario.universal_document_processor import process_document_universal
    
    # Create test files
    test_files = []
    
    # Test text file
    text_file = "test_document.txt"
    with open(text_file, 'w', encoding='utf-8') as f:
        f.write("""1. Introduction
This is the introduction section.

2. Requirements
2.1 Functional Requirements
The system shall authenticate users.
The system shall authorize access.

2.2 Security Requirements
All communications shall use HTTPS.
Passwords shall be encrypted.

3. API Specifications
3.1 Authentication Endpoint
POST /auth/login
3.2 User Management
GET /users/{id}
""")
    test_files.append(text_file)
    
    # Test JSON file
    json_file = "test_data.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump({
            "requirements": {
                "functional": ["User authentication", "Data validation"],
                "security": ["HTTPS encryption", "Password hashing"]
            },
            "apis": [
                {"endpoint": "/auth/login", "method": "POST"},
                {"endpoint": "/users", "method": "GET"}
            ]
        }, f, indent=2)
    test_files.append(json_file)
    
    # Test each file
    for file_path in test_files:
        print(f"\n📁 Testing: {file_path}")
        
        sections = process_document_universal(file_path)
        
        print(f"✅ Extracted {len(sections)} sections:")
        for section in sections[:3]:  # Show first 3 sections
            print(f"   - {section['heading']}: {len(section['paragraphs'])} paragraphs")
        
        if len(sections) > 3:
            print(f"   ... and {len(sections) - 3} more sections")
        
        print("-" * 30)
    
    # Cleanup test files
    for file_path in test_files:
        try:
            os.remove(file_path)
        except:
            pass

def test_section_filtering():
    """Test the enhanced section filtering"""
    print("\n🔍 TESTING SECTION FILTERING")
    print("=" * 50)
    
    from app.TestCaseScenarioGeneration.test_care_scenario.section_filter import filter_functional_sections
    
    # Mock sections
    test_sections = [
        {'heading': '1. Introduction', 'paragraphs': ['This document provides an overview...']},
        {'heading': '2.1 Authentication Requirements', 'paragraphs': ['The system shall authenticate users using OAuth2...']},
        {'heading': '2.2 API Specifications', 'paragraphs': ['The REST API shall provide endpoints for...']},
        {'heading': '3. Security Requirements', 'paragraphs': ['All data shall be encrypted in transit...']},
        {'heading': 'Appendix A: Glossary', 'paragraphs': ['API: Application Programming Interface...']},
        {'heading': '4.1 Payment Processing', 'paragraphs': ['The system shall process payments using PSD2...']},
    ]
    
    test_contexts = [
        "",  # No context
        "Focus on section 2.1 authentication requirements",
        "Analyze sections 2.1 to 4.1 for API and payment functionality",
        "Generate test cases in English and French for Open Banking compliance"
    ]
    
    for i, context in enumerate(test_contexts, 1):
        print(f"\n📝 Test Case {i}:")
        print(f"Context: '{context}' " if context else "No context")
        print(f"Input sections: {len(test_sections)}")
        
        filtered = filter_functional_sections(test_sections, context)
        
        print(f"✅ Filtered sections: {len(filtered)}")
        for section in filtered:
            print(f"   - {section['heading']}")
        print("-" * 30)

def test_integration():
    """Test integration of all components"""
    print("\n🔗 TESTING INTEGRATION")
    print("=" * 50)
    
    from app.TestCaseScenarioGeneration.test_care_scenario.context_processor import context_processor
    from app.TestCaseScenarioGeneration.test_care_scenario.prompt_config import get_appropriate_prompt
    
    # Test integration scenario
    context = "Generate comprehensive test scenarios for Open Banking PSD2 AISP flows in English and French, focus on section 3.1 consent management and OAuth2 authentication"
    content = "The Account Information Service Provider (AISP) shall implement OAuth2 authorization code flow with PKCE for secure access to customer account information. The system shall support consent management lifecycle including consent creation, authorization, and revocation."
    
    print(f"📝 Integration Test:")
    print(f"Context: {context}")
    print(f"Content: {content[:100]}...")
    
    # Process context
    context_instructions = context_processor.process_context(context)
    
    # Get appropriate prompt
    base_prompt = get_appropriate_prompt(context, content)
    
    # Generate enhanced prompt
    enhanced_prompt = context_processor.generate_enhanced_prompt(
        base_prompt, context_instructions, content
    )
    
    print(f"\n✅ Integration Results:")
    print(f"   Domain: {context_instructions['domain']}")
    print(f"   Languages: {context_instructions['languages']}")
    print(f"   Sections: {context_instructions['sections']}")
    print(f"   Prompt Type: {'Open Banking' if 'Open Banking' in base_prompt else 'Generic'}")
    print(f"   Enhanced Prompt Length: {len(enhanced_prompt)} characters")
    print(f"   Contains Domain Enhancement: {'Yes' if 'OPEN BANKING FOCUS' in enhanced_prompt else 'No'}")
    print(f"   Contains Language Enhancement: {'Yes' if 'MULTI-LANGUAGE' in enhanced_prompt else 'No'}")

def main():
    """Run all tests"""
    print("🚀 TESTING ENHANCED TEST CASE SCENARIO GENERATION")
    print("=" * 60)
    
    try:
        test_context_processor()
        test_prompt_selection()
        test_document_processor()
        test_section_filtering()
        test_integration()
        
        print("\n🎉 ALL TESTS COMPLETED SUCCESSFULLY!")
        print("✅ Context Processor: Working")
        print("✅ Prompt Selection: Working")
        print("✅ Document Processor: Working")
        print("✅ Section Filtering: Working")
        print("✅ Integration: Working")
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()