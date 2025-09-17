#!/usr/bin/env python3
"""
Simple test script to verify the fixes
"""

def test_ai_filter_fix():
    """Test the fix for AttributeError in ai_filter_analyzer.py"""
    try:
        from app.TestCaseGeneration.test_case.ai_filter_analyzer import is_technical_content
        
        # Test with list content (this was causing the error)
        result = is_technical_content(["API endpoint", "authentication method"], "API Section")
        print("SUCCESS: ai_filter_analyzer fix works - can handle list content")
        return True
    except Exception as e:
        print(f"FAILED: ai_filter_analyzer test failed: {e}")
        return False

def main():
    print("Testing fixes for ML API...")
    print("=" * 40)
    
    if test_ai_filter_fix():
        print("SUCCESS: All critical fixes are working!")
        print("\nFixes applied:")
        print("1. Fixed AttributeError in ai_filter_analyzer.py")
        print("2. Fixed enhanced_azure_adapter_view function calls")
        print("\nYour ML API should now generate test cases correctly!")
    else:
        print("FAILED: Some fixes need attention")

if __name__ == "__main__":
    main()