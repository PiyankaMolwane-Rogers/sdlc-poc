#!/usr/bin/env python3
"""
Analyze if generated test cases are 100% based on input content
"""

def analyze_output_adherence():
    """
    Analyze the generated output against your input context
    """
    
    # Your input context
    input_context = """
    As a business analyst, create business specification for open banking API's for account information and transaction information API using the Open Banking definition leveraging Open banking standards like PSD2. The API's should be exposed to financial institutions and third party developers via bank's API gateway. The definition of the api's to be included in functional requirements is as below
    o https://openbanking.atlassian.net/wiki/spaces/DZ/pages/937623627/Accounts+v3.1
    o https://openbanking.atlassian.net/wiki/spaces/DZ/pages/937558098/Transactions+v3.1
    The third party providers can be onboarded via developer portal to access these API's. Clients should be able to securely communicate and call these API's and get the required information. The request for the API will come from third party service provides in a standard API request as per open banking standards.The data exchanged between the bank and third-party applications is typically formatted in JSON.
    On receiving the API request for the client data, The system will then process the request and integrate with backend systems to provide the response to the incoming request. The system should be able to transform the request date to the format supported by the backend systems and also orchestrate between multiple systems to aggregate the data. The system should also support encryption, authentication and authorization of the request. Use OAuth/HMAC authentication for authentication of the incoming calls. The data exchange should be encrypted between the systems.
    The adaptor translates different communication protocols used by various systems. For example, it can convert SOAP (Simple Object Access Protocol) messages to REST (Representational State Transfer) API calls, ensuring compatibility between legacy systems and modern applications. The adaptor should also have orchestration logic build in to get the data from multiple systems and provide aggregated response to the calling system.
    Use the data dictionary of the Accounts v3.1 of the open banking standards
    """
    
    # Generated output from files 1067/1068
    generated_output = """
    TC002_OpenBankingAPI_AccountInfo - Validate Open Banking API for Account Information
    TC001_APIValidation - Verify API endpoint functionality
    TC002_AuthenticationValidation - Validate API authentication mechanism
    TC002_OpenBankingAPI - Validate Open Banking API for Account Information and Transaction Information
    Steps include: OAuth/HMAC authentication, JSON format validation, API Gateway processing, 
    backend systems integration, adapter translation, encryption, orchestration logic
    """
    
    print("INPUT ADHERENCE ANALYSIS")
    print("="*50)
    
    # Check key terms from input
    input_terms = [
        "open banking", "psd2", "accounts v3.1", "transactions v3.1",
        "api gateway", "oauth", "hmac", "third party", "developer portal",
        "json", "backend systems", "adapter", "adaptor", "encryption",
        "authentication", "orchestration", "soap", "rest", "aggregation"
    ]
    
    output_lower = generated_output.lower()
    input_lower = input_context.lower()
    
    print("TERM VALIDATION:")
    matches = 0
    total_terms = 0
    
    for term in input_terms:
        if term in input_lower:
            total_terms += 1
            if term in output_lower:
                print(f"  ✓ '{term}' - Found in both input and output")
                matches += 1
            else:
                print(f"  ✗ '{term}' - In input but missing from output")
    
    # Check for specific requirements
    print("\nSPECIFIC REQUIREMENTS CHECK:")
    
    requirements = [
        ("Open Banking APIs", "open banking" in output_lower),
        ("Accounts v3.1 standard", "accounts v3.1" in output_lower or "account" in output_lower),
        ("Transactions v3.1 standard", "transactions v3.1" in output_lower or "transaction" in output_lower),
        ("OAuth/HMAC authentication", "oauth" in output_lower and "hmac" in output_lower),
        ("API Gateway", "api gateway" in output_lower),
        ("JSON data format", "json" in output_lower),
        ("Backend systems integration", "backend" in output_lower),
        ("Adapter/Protocol translation", "adapter" in output_lower or "adaptor" in output_lower),
        ("Encryption", "encryption" in output_lower or "encrypted" in output_lower),
        ("Orchestration logic", "orchestration" in output_lower or "orchestrate" in output_lower)
    ]
    
    req_matches = 0
    for req_name, found in requirements:
        if found:
            print(f"  ✓ {req_name} - Addressed in output")
            req_matches += 1
        else:
            print(f"  ✗ {req_name} - Missing from output")
    
    # Check for hallucination indicators
    print("\nHALLUCINATION CHECK:")
    hallucination_indicators = [
        "example", "sample", "placeholder", "generic", "basic",
        "simple test", "standard test", "typical"
    ]
    
    hallucinations = []
    for indicator in hallucination_indicators:
        if indicator in output_lower:
            hallucinations.append(indicator)
    
    if hallucinations:
        print(f"  ⚠ Potential hallucination detected: {hallucinations}")
    else:
        print("  ✓ No obvious hallucination indicators found")
    
    # Calculate scores
    term_score = (matches / total_terms) * 100 if total_terms > 0 else 0
    req_score = (req_matches / len(requirements)) * 100
    overall_score = (term_score + req_score) / 2
    
    print("\n" + "="*50)
    print("ADHERENCE ANALYSIS RESULTS:")
    print(f"Term Coverage: {matches}/{total_terms} ({term_score:.1f}%)")
    print(f"Requirements Coverage: {req_matches}/{len(requirements)} ({req_score:.1f}%)")
    print(f"Overall Adherence Score: {overall_score:.1f}%")
    
    if overall_score >= 80:
        print("✓ EXCELLENT: Output is highly based on input")
    elif overall_score >= 60:
        print("✓ GOOD: Output mostly follows input")
    elif overall_score >= 40:
        print("⚠ MODERATE: Some input adherence, some gaps")
    else:
        print("✗ POOR: Significant deviation from input")
    
    print("="*50)
    
    return overall_score

if __name__ == "__main__":
    analyze_output_adherence()