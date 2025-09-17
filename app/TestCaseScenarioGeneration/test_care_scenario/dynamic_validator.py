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
    """Dynamic validation that works for any document"""
    print("🔍 DYNAMIC INPUT ADHERENCE VALIDATION")
    print("="*60)
    
    # Extract key terms dynamically
    key_terms = extract_key_terms_from_input(input_content)
    output_lower = generated_output.lower()
    
    validation_results = {}
    total_terms = 0
    covered_terms = 0
    
    # Validate each category
    for category, terms in key_terms.items():
        if not terms:
            continue
            
        print(f"\n📋 {category.upper()} TERMS VALIDATION:")
        
        for term in terms:
            total_terms += 1
            term_clean = term.strip()
            
            if term_clean in output_lower:
                print(f"   ✅ '{term_clean}' - Found in output")
                validation_results[f"{category}_{term_clean}"] = True
                covered_terms += 1
            else:
                print(f"   ❌ '{term_clean}' - Missing from output")
                validation_results[f"{category}_{term_clean}"] = False
    
    # Calculate adherence score
    adherence_score = (covered_terms / total_terms * 100) if total_terms > 0 else 100
    
    print(f"\n📊 DYNAMIC ADHERENCE SCORE:")
    print(f"   Covered: {covered_terms}/{total_terms} terms")
    print(f"   Score: {adherence_score:.1f}%")
    
    if adherence_score >= 90:
        print("   🎯 EXCELLENT: High input adherence")
    elif adherence_score >= 70:
        print("   ✅ GOOD: Acceptable input adherence")
    else:
        print("   ❌ POOR: Many terms missing from output")
    
    return adherence_score, validation_results, key_terms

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