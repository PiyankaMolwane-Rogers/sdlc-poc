"""
Test Smart Cache System - Verify collision prevention and context awareness
"""

from app.utils.enterprise_smart_cache import enterprise_cache
from app.utils.smart_semantic_extractor import SmartSemanticExtractor

def test_cache_collision_prevention():
    """Test that different contexts create different cache entries"""
    
    print("🧪 Testing Smart Cache Collision Prevention")
    print("=" * 50)
    
    # Same document, different contexts
    document_content = "Delete DFS interface detailed specification content..."
    
    context1 = "Test cases generation for the given document."
    context2 = "Generate testcases in Portals: Unison Language - EN & FR Mix & match of Browsers: Edge, Chrome, Firefox, Safari Validations: Cookies banner, link for privacy policy in cookie banner"
    
    llm_params = {"temperature": 0.1, "max_tokens": 8000}
    metadata = {"filename": "Delete_DFS_v2.4.2.pdf", "type": "pdf"}
    
    # Test semantic extraction
    extractor = SmartSemanticExtractor()
    
    print("\n1. Testing Semantic Extraction:")
    sem1 = extractor.extract_semantics(context1)
    sem2 = extractor.extract_semantics(context2)
    
    print(f"Context 1 semantics: {sem1}")
    print(f"Context 2 semantics: {sem2}")
    
    similarity = extractor.calculate_semantic_similarity(context1, context2)
    print(f"Semantic similarity: {similarity:.2%}")
    
    # Test cache key generation
    print("\n2. Testing Cache Key Generation:")
    
    def mock_generator1():
        return "Generic test cases for DFS deletion API functionality"
    
    def mock_generator2():
        return "Cookie banner test cases in English and French for Edge, Chrome, Firefox, Safari browsers"
    
    # First request
    response1 = enterprise_cache.get_or_generate(
        document_content=document_content,
        context=context1,
        llm_params=llm_params,
        metadata=metadata,
        generator_func=mock_generator1
    )
    
    # Second request (should generate different response)
    response2 = enterprise_cache.get_or_generate(
        document_content=document_content,
        context=context2,
        llm_params=llm_params,
        metadata=metadata,
        generator_func=mock_generator2
    )
    
    print(f"\nResponse 1: {response1[:100]}...")
    print(f"Response 2: {response2[:100]}...")
    
    # Verify they are different
    if response1 != response2:
        print("✅ SUCCESS: Different contexts generated different responses")
    else:
        print("❌ FAILURE: Same response for different contexts")
    
    # Test cache hit for same context
    print("\n3. Testing Cache Hit for Same Context:")
    
    response1_cached = enterprise_cache.get_or_generate(
        document_content=document_content,
        context=context1,
        llm_params=llm_params,
        metadata=metadata,
        generator_func=lambda: "This should not be called"
    )
    
    if response1 == response1_cached:
        print("✅ SUCCESS: Same context returned cached response")
    else:
        print("❌ FAILURE: Cache miss for identical context")
    
    # Display cache statistics
    print("\n4. Cache Statistics:")
    stats = enterprise_cache.get_cache_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")

def test_semantic_variations():
    """Test semantic understanding of context variations"""
    
    print("\n🔍 Testing Semantic Context Variations")
    print("=" * 50)
    
    extractor = SmartSemanticExtractor()
    
    test_cases = [
        ("Test in English and French", "Generate test cases for EN & FR languages"),
        ("Test on Chrome browser", "Test on Chrome, Firefox, and Safari"),
        ("Validate cookies banner", "Test cookies and privacy policy"),
        ("Test API functionality", "Test UI cookies and privacy policy")
    ]
    
    for i, (context1, context2) in enumerate(test_cases, 1):
        similarity = extractor.calculate_semantic_similarity(context1, context2)
        print(f"{i}. '{context1}' vs '{context2}'")
        print(f"   Similarity: {similarity:.2%}")
        
        if similarity > 0.95:
            print("   → Would use SAME cache entry ✅")
        elif similarity < 0.3:
            print("   → Would use DIFFERENT cache entries ✅")
        else:
            print("   → Would analyze deeper 🔍")
        print()

if __name__ == "__main__":
    test_cache_collision_prevention()
    test_semantic_variations()