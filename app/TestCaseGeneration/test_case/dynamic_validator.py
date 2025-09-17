import re
from collections import Counter

def extract_key_terms_from_input(input_content):
    """Dynamically extract key terms from any input document"""
    input_lower = input_content.lower()
    
    # Extract technical terms (APIs, protocols, standards)
    technical_patterns = [
        r'\b[a-z]+\s*api\b',  # API terms
        r'\b[a-z]+\s*v\d+\.\d+\b',  # Version numbers
        r'\b[a-z]+\s*protocol\b',  # Protocols
        r'\boauth\b', r'\brest\b', r'\bsoap\b', r'\bjson\b', r'\bxml\b',
        r'\bhttp[s]?\b', r'\btls\b', r'\bssl\b', r'\baes\b',
        r'\bpsd2\b', r'\bhmac\b', r'\bjwt\b'
    ]
    
    # Extract system components
    system_patterns = [
        r'\b[a-z]+\s*gateway\b',
        r'\b[a-z]+\s*server\b',
        r'\b[a-z]+\s*service\b',
        r'\b[a-z]+\s*portal\b',
        r'\bdatabase\b', r'\badaptor?\b', r'\bbackend\b'
    ]
    
    # Extract URLs
    url_pattern = r'https?://[^\s]+'
    
    # Extract business terms
    business_patterns = [
        r'\bthird\s*party\b',
        r'\bdeveloper\b',
        r'\bauthentication\b',
        r'\bauthorization\b',
        r'\bencryption\b',
        r'\baggregation\b',
        r'\borchestration\b'
    ]
    
    extracted_terms = {
        'technical': [],
        'systems': [],
        'urls': [],
        'business': []
    }
    
    # Extract all patterns
    for pattern in technical_patterns:
        matches = re.findall(pattern, input_lower)
        extracted_terms['technical'].extend(matches)
    
    for pattern in system_patterns:
        matches = re.findall(pattern, input_lower)
        extracted_terms['systems'].extend(matches)
    
    urls = re.findall(url_pattern, input_content)
    extracted_terms['urls'].extend(urls)
    
    for pattern in business_patterns:
        matches = re.findall(pattern, input_lower)
        extracted_terms['business'].extend(matches)
    
    # Remove duplicates and clean up
    for category in extracted_terms:
        extracted_terms[category] = list(set(extracted_terms[category]))
    
    return extracted_terms

def validate_dynamic_adherence(input_content, generated_output):
    """Universal dynamic validation that adapts to any domain"""
    print("🔍 UNIVERSAL DYNAMIC INPUT ADHERENCE VALIDATION")
    print("="*60)
    
    # Import universal adapter
    try:
        from .universal_adapter import universal_adapter
        
        # Analyze domain and get adaptive criteria
        domain, _ = universal_adapter.analyze_context_domain(input_content)
        expected_terms = universal_adapter.adapt_validation_criteria(domain, [])
        
        print(f"\n🌍 DETECTED DOMAIN: {domain.upper()}")
        print(f"📋 ADAPTIVE VALIDATION CRITERIA: {len(expected_terms)} terms")
        
    except ImportError:
        print("⚠️ Universal adapter not available, using basic validation")
        expected_terms = extract_key_terms_from_input(input_content)
        domain = 'general'
    
    output_lower = generated_output.lower()
    
    covered_terms = 0
    missing_terms = []
    
    # Validate against adaptive criteria
    print(f"\n📋 DOMAIN-ADAPTIVE VALIDATION ({domain.upper()}):")
    
    for term in expected_terms:
        term_clean = term.strip().lower()
        
        if term_clean in output_lower:
            print(f"   ✅ '{term_clean}' - Found in output")
            covered_terms += 1
        else:
            print(f"   ❌ '{term_clean}' - Missing from output")
            missing_terms.append(term_clean)
    
    # Calculate adaptive score with domain bonuses
    total_terms = len(expected_terms)
    base_score = (covered_terms / total_terms * 100) if total_terms > 0 else 100
    
    # Domain-specific bonus scoring
    domain_bonus = 0
    domain_indicators = {
        'financial': ['account', 'payment', 'banking', 'transaction', 'oauth', 'api'],
        'technology': ['api', 'system', 'service', 'data', 'authentication'],
        'general': ['user', 'process', 'validation', 'system']
    }
    
    if domain in domain_indicators:
        for indicator in domain_indicators[domain]:
            if indicator in output_lower:
                domain_bonus += 3
    
    final_score = min(100, base_score + domain_bonus)
    
    print(f"\n📊 UNIVERSAL DYNAMIC ADHERENCE SCORE:")
    print(f"   Domain: {domain}")
    print(f"   Covered: {covered_terms}/{total_terms} terms")
    print(f"   Base Score: {base_score:.1f}%")
    print(f"   Domain Bonus: +{domain_bonus}%")
    print(f"   Final Score: {final_score:.1f}%")
    
    if final_score >= 85:
        print("   🎯 EXCELLENT: Strong domain alignment")
    elif final_score >= 65:
        print("   ✅ GOOD: Acceptable domain coverage")
    else:
        print("   ⚠️ NEEDS IMPROVEMENT: Consider adding more domain-specific content")
    
    return final_score, {
        'covered_terms': covered_terms,
        'total_terms': total_terms,
        'missing_terms': missing_terms[:3],  # Show only top 3 missing
        'domain': domain,
        'domain_bonus': domain_bonus
    }, expected_terms

def get_missing_terms_for_prompt(input_content, generated_output):
    """Get missing terms to add to next prompt"""
    key_terms = extract_key_terms_from_input(input_content)
    output_lower = generated_output.lower()
    
    missing_terms = []
    for category, terms in key_terms.items():
        for term in terms:
            if term.strip() not in output_lower:
                missing_terms.append(term.strip())
    
    return missing_terms