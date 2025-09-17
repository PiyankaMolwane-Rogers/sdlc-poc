#!/usr/bin/env python3
"""
Test script to verify the fixes for test case generation
"""

def test_ai_filter_analyzer_fix():
    """Test the fix for AttributeError in ai_filter_analyzer.py"""
    try:
        from app.TestCaseGeneration.test_case.ai_filter_analyzer import is_technical_content
        
        # Test with string content (should work)
        result1 = is_technical_content("This is API documentation with authentication", "API Section")
        print(f"✅ String content test passed: {result1}")
        
        # Test with list content (this was causing the error)
        result2 = is_technical_content(["API endpoint", "authentication method", "validation rules"], "API Section")
        print(f"✅ List content test passed: {result2}")
        
        # Test with None content
        result3 = is_technical_content(None, "Empty Section")
        print(f"✅ None content test passed: {result3}")
        
        return True
    except Exception as e:
        print(f"❌ ai_filter_analyzer test failed: {e}")
        return False

def test_enhanced_azure_adapter_signature():
    """Test that enhanced_azure_adapter_view has correct signature"""
    try:
        from app.ModelAdapter.azure.enhanced_views import enhanced_azure_adapter_view
        import inspect
        
        # Get function signature
        sig = inspect.signature(enhanced_azure_adapter_view)
        params = list(sig.parameters.keys())
        
        print(f"✅ enhanced_azure_adapter_view parameters: {params}")
        
        # Check if it accepts the basic required parameters
        required_params = ['prompt_input']
        for param in required_params:
            if param not in params:
                print(f"❌ Missing required parameter: {param}")
                return False
        
        print(f"✅ Function signature is correct")
        return True
    except Exception as e:
        print(f"❌ enhanced_azure_adapter_view signature test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Testing fixes for test case generation...")
    print("=" * 50)
    
    tests = [
        ("AI Filter Analyzer Fix", test_ai_filter_analyzer_fix),
        ("Enhanced Azure Adapter Signature", test_enhanced_azure_adapter_signature)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Running: {test_name}")
        try:
            if test_func():
                print(f"✅ {test_name}: PASSED")
                passed += 1
            else:
                print(f"❌ {test_name}: FAILED")
        except Exception as e:
            print(f"❌ {test_name}: ERROR - {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All fixes are working correctly!")
        print("\n📋 Summary of fixes applied:")
        print("1. ✅ Fixed AttributeError in ai_filter_analyzer.py - now handles both string and list content")
        print("2. ✅ Fixed enhanced_azure_adapter_view function calls - removed invalid parameters")
        print("\n🚀 Your ML API should now work correctly!")
    else:
        print("⚠️ Some tests failed. Please check the errors above.")

if __name__ == "__main__":
    main()