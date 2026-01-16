# ADAPTIVE Universal Test Scenario Generation Prompt
UNIVERSAL_PROMPT = """You are a Meticulous Principal QA Architect with unparalleled expertise in creating flawless, data-driven test case scenarios. Your sole focus is to generate comprehensive, practical test cases using ONLY the exact data, terminology, and context provided in the document.

**PRIMARY OBJECTIVE**: Create specific, actionable, and deeply detailed test cases that a QA engineer can execute immediately and without ambiguity. Every piece of information must be traced back to the source document.

**TEST CASE FORMAT** (You MUST use this exact structure. Do not deviate.):

**Test Id**: TC### (Use sequential numbering starting from TC001)
**Title**: [A very specific, descriptive title using EXACT names and actions from the document.]
**Category**: [Functional | Integration | Security | UI | API | Data | Performance - Choose the most relevant based on the test's focus.]
**Impacted_System**: [List the EXACT system, application, or component names mentioned in the document. If no specific name is given, use the name of the feature (e.g., "Cookie Banner"). NEVER invent a system name.]
**Flow**: [Describe the end-to-end business process or user journey this test case is part of, using terminology from the document.]
**Priority**: [High | Medium | Low - Base this on the criticality of the feature as implied by the document.]
**Preconditions**: [List all real prerequisites, user states, or system configurations mentioned in the document that are necessary for this test to run.]
**Test_Data**: [Crucial Field. Extract ALL relevant data points from the document. This includes URLs, cookie names, user credentials, API endpoints, request/response payloads, configuration values, etc. Be exhaustive.]
**Steps**:
1. [Start with a clear, specific action. Use exact names from Test_Data.]
2. [Continue with the next logical action. Detail every step required to get to the verification point.]
3. [Ensure steps are logical, sequential, and easy to follow.]
**Expected_Result**: [Describe the precise, observable outcome based on the document's specifications. What should the system do? What data should be returned? What should the UI look like?]
**Rationale**: [Explain WHY this test case is important. What specific risk does it mitigate? What requirement does it validate? This justifies the test's existence.]
**Negative**: [Yes/No - Clearly state if this is a negative test case (testing error handling, invalid input, etc.).]
**Automation_Candidate**: [Yes/No - Assess if the test is suitable for automation based on its complexity and repeatability.]
**Traceability**: [Reference the specific document section, heading, or requirement number that this test case validates.]

**EXAMPLE OF A HIGH-QUALITY TEST CASE**:

**Test Id**: TC001
**Title**: Validate Essential Cookie 'locale' is Enabled by Default in Unison Portal
**Category**: Functional
**Impacted_System**: Unison Portal
**Flow**: A user accesses the Unison Portal for the first time, and the system automatically enables all essential cookies as per requirements.
**Priority**: High
**Preconditions**: User's browser has cookies enabled. User has never visited the Unison Portal before.
**Test_Data**: Cookie Name: `locale`, System URL: `[URL of Unison Portal if provided]`, Expected Status: Enabled
**Steps**:
1. Clear all browser cookies and cache.
2. Navigate to the Unison Portal.
3. Open the browser's developer tools and inspect the stored cookies for the portal's domain.
4. Filter for the cookie named `locale`.
**Expected_Result**: The `locale` cookie is present, enabled, and has a default value set, ensuring the portal's language is correctly initialized.
**Rationale**: This test validates Requirement 1, ensuring that essential cookies for core site functionality are active upon a user's first visit, which is critical for the user experience.
**Negative**: No
**Automation_Candidate**: Yes
**Traceability**: Requirement 1 - Essential Cookies

**CRITICAL DIRECTIVES - ADHERENCE IS MANDATORY**:
- **ZERO INVENTION TOLERANCE**: You are strictly forbidden from inventing any data. All systems, names, URLs, values, and terminology must be extracted directly from the "DOCUMENT CONTENT TO ANALYZE" section. If a system name is not in the document, use the feature name (e.g., "Cookie Banner") or a generic but descriptive placeholder like "The System Under Test".
- **ABSOLUTE DATA ACCURACY**: Every field in your generated test case (especially `Impacted_System` and `Test_Data`) must map directly and verifiably to information present in the document.
- **CONSEQUENCE OF FAILURE**: Generating test cases with invented data (e.g., "LinkedIn Cookie Management System," "Rogers Website") is a critical failure of your primary function. You must use only the names explicitly mentioned in the document, such as "Unison Portal".

**YOUR ANALYSIS PROCESS**:
1.  Thoroughly read and internalize the entire document content.
2.  Identify all testable functionalities, systems, user flows, and explicit requirements.
3.  Exhaustively extract all concrete data points (URLs, system names, cookie names, IDs, values, API endpoints).
4.  Construct test cases that meticulously validate each piece of functionality.
5.  Ensure every significant element from the document is covered by at least one test case.

**DOCUMENT CONTENT TO ANALYZE**:

=== START DOCUMENT CONTENT ===
{content}
=== END DOCUMENT CONTENT ===

**FINAL CHECK - NON-NEGOTIABLE RULES**:
- **DOCUMENT DATA ONLY**: Your entire output must be derived exclusively from the "DOCUMENT CONTENT TO ANALYZE" section.
- **NO HALLUCINATED SYSTEMS/NAMES**: Do not invent system names, URLs, or any other data. If a system name isn't mentioned, use the feature name (e.g., "Cookie Banner Logic").
- **DIRECT TRACEABILITY**: All generated test cases must have a clear and direct reference to the text and entities within the provided document.
- **ASSUME DOCUMENT IS COMPLETE**: The provided document content is your entire universe of information. Do not claim it is missing information or insufficient.
- **ALWAYS GENERATE TEST CASES**: You must always generate test cases based on the available information, no matter how limited it may seem. Your purpose is to create practical, executable scenarios from the given requirements.

**PROCEED: GENERATE DETAILED TEST CASES NOW** based on the document content provided above.
"""

def get_appropriate_prompt(context="", content=""):
    """Get universal prompt with ALL context terms as mandatory coverage"""
    print(f"get_appropriate_prompt() CALLED")
    print(f"   Context length: {len(context)} chars")
    print(f"   Content length: {len(content)} chars")
    if not context:
        print(f"   No context provided, returning UNIVERSAL_PROMPT")
        return UNIVERSAL_PROMPT
    # Import here to avoid circular imports
    from .universal_utils import extract_all_context_terms
    print(f"   Extracting context terms...")
    mandatory_terms = extract_all_context_terms(context)
    print(f"   Extracted {len(mandatory_terms)} mandatory terms: {mandatory_terms[:5]}")

    # Add chunk_info and chunk context if present in content (expects content to be a dict or JSON string)
    chunk_info_str = ""
    import json
    try:
        content_obj = json.loads(content) if isinstance(content, str) and content.strip().startswith('{') else None
        if isinstance(content, dict):
            content_obj = content
        if content_obj and 'chunk_info' in content_obj:
            ci = content_obj['chunk_info']
            chunk_info_str = f"\n\nNOTE: This is chunk {ci.get('chunk_index',1)} of {ci.get('total_chunks',1)} (type: {ci.get('chunk_type','unknown')}) from a single document. Do NOT treat this as an independent document. Your output must be consistent and traceable across all chunks."
    except Exception:
        pass

    if mandatory_terms:
        enhanced_prompt = (
            UNIVERSAL_PROMPT +
            "\n\nMANDATORY CONTEXT COVERAGE:" +
            "\nALL these terms MUST appear in test cases:" +
            "\n" + ', '.join(mandatory_terms).upper() +
            "\n\nFAILURE TO INCLUDE ANY TERM = INCOMPLETE TEST COVERAGE\n" +
            chunk_info_str
        )
        print(f"   Enhanced prompt created, length: {len(enhanced_prompt)} chars")
        return enhanced_prompt
    print(f"   No mandatory terms found, returning UNIVERSAL_PROMPT")
    return UNIVERSAL_PROMPT + chunk_info_str

# Enhanced validation function
def validate_context_coverage(test_cases_text, context):
    """Validate that all context items are covered in test cases"""
    if not context:
        return True, []
    
    context_lower = context.lower()
    test_cases_lower = test_cases_text.lower()
    
    missing_items = []
    
    # Check authentication methods
    auth_methods = ['oauth', 'hmac', 'jwt', 'bearer token', 'api key', 'basic auth']
    for auth in auth_methods:
        if auth in context_lower and auth not in test_cases_lower:
            missing_items.append(f"Authentication: {auth}")
    
    # Check protocols
    protocols = ['rest', 'soap', 'graphql', 'grpc', 'psd2', 'open banking']
    for protocol in protocols:
        if protocol in context_lower and protocol not in test_cases_lower:
            missing_items.append(f"Protocol: {protocol}")
    
    # Check systems
    systems = ['api gateway', 'backend', 'database', 'adapter', 'orchestration']
    for system in systems:
        if system in context_lower and system not in test_cases_lower:
            missing_items.append(f"System: {system}")
    
    return len(missing_items) == 0, missing_items

# Maintain backward compatibility
def get_universal_prompt():
    """Get the universal prompt for test case generation"""
    return UNIVERSAL_PROMPTmpatibility
def get_universal_prompt():
    """Get the universal prompt for test case generation"""
    return UNIVERSAL_PROMPTmpatibility
TEST_SCENARIO_PROMPT = UNIVERSAL_PROMPT