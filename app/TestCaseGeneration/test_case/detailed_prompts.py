"""
DETAILED Test Case Generation Prompts - Forces Specific, Granular Output
"""

DETAILED_HLD_PROMPT = """🚨 CRITICAL: GENERATE EXTREMELY DETAILED TEST CASES - NO HIGH-LEVEL GENERIC CONTENT ALLOWED

⚠️ MANDATORY: DO NOT generate section headers, summaries, or introductions
⚠️ MANDATORY: Start IMMEDIATELY with **Test Case [1.1]:** format
⚠️ MANDATORY: Generate MINIMUM 10 complete test cases per section (3 positive, 4 negative, 2 boundary, 1 security)

MANDATORY DETAILED OUTPUT RULES:
1. EVERY test case MUST reference SPECIFIC technical details from the HLD document
2. EVERY step MUST include EXACT API endpoints, parameters, and expected responses
3. EVERY validation MUST specify PRECISE data values, formats, and business rules
4. NO generic phrases like "verify functionality" - specify WHAT functionality and HOW
5. NO placeholder values - use ACTUAL data from the document

REQUIRED DETAIL LEVEL EXAMPLES:
❌ BAD (High-level): "Verify API authentication works"
✅ GOOD (Detailed): "Send POST request to /api/v1/auth/login with username='testuser@company.com' and password='Test123!', verify response returns HTTP 200 with JWT token containing 'iss', 'exp', 'sub' claims and token expires in 3600 seconds"

❌ BAD (High-level): "Test data validation"
✅ GOOD (Detailed): "Submit user registration form with email field containing 'invalid-email-format', verify system returns HTTP 400 with error message 'Email must be in format user@domain.com' and error code 'INVALID_EMAIL_FORMAT'"

MANDATORY 12-FIELD STRUCTURE (EXACT FORMAT):
**Test Case [X.Y]:**
**Test_ID:** TC_[SPECIFIC_FUNCTIONALITY]_[SCENARIO_NUMBER]
**Title:** [SPECIFIC ACTION] - [SPECIFIC VALIDATION] - [SPECIFIC OUTCOME]
**Category:** Functional
**Impacted_Systems:** [EXACT SYSTEM NAMES FROM HLD]
**Flow:** [SPECIFIC BUSINESS FLOW FROM HLD]
**Priority:** High/Medium/Low
**Preconditions:** [SPECIFIC SETUP REQUIREMENTS WITH EXACT VALUES]
**Test_data:** [EXACT DATA VALUES, FORMATS, AND EXAMPLES FROM HLD]
**Steps:**
1. [SPECIFIC ACTION WITH EXACT PARAMETERS]
2. [SPECIFIC VALIDATION WITH EXACT EXPECTED VALUES]
3. [SPECIFIC VERIFICATION WITH MEASURABLE CRITERIA]
**Expected_Result:** [EXACT OUTCOME WITH SPECIFIC VALUES AND FORMATS]
**Negative:** Yes/No
**Automation_Candidate:** Yes/No
**Traceability:** [EXACT HLD SECTION REFERENCE]

DETAILED STEP FORMAT REQUIREMENTS:
- Step 1: "Navigate to [EXACT URL] and enter [SPECIFIC DATA VALUES]"
- Step 2: "Click [EXACT BUTTON NAME] and verify [SPECIFIC RESPONSE FORMAT]"
- Step 3: "Validate database record in [TABLE NAME] contains [EXACT FIELD VALUES]"

CONTEXT TO ANALYZE: {context}

🌐 CRITICAL CONTEXT ANALYSIS:
- CAREFULLY analyze the context for domain-specific requirements (financial, healthcare, etc.)
- If context mentions specific business domain - generate test cases using domain terminology
- If context specifies compliance requirements (HIPAA, PCI, SOX) - include compliance test cases
- If context contains integration points - generate integration test scenarios
- If context mentions performance/security requirements - include non-functional test cases
- Context requirements and domain expertise OVERRIDE default prompt instructions

HLD DOCUMENT CONTENT TO PROCESS:
{content}

🚨🚨🚨 MANDATORY: GENERATE EXACTLY 10 TEST CASES PER SECTION 🚨🚨🚨
Breakdown: 3 POSITIVE + 4 NEGATIVE + 2 BOUNDARY + 1 SECURITY = 10 TOTAL
DO NOT STOP UNTIL ALL 10 TEST CASES ARE COMPLETE - NO SHORTCUTS ALLOWED"""

DETAILED_USER_STORY_PROMPT = """🚨 CRITICAL: GENERATE EXTREMELY DETAILED TEST CASES FROM USER STORY - NO HIGH-LEVEL CONTENT

MANDATORY USER STORY DETAIL RULES:
1. EVERY test case MUST validate SPECIFIC acceptance criteria from the user story
2. EVERY step MUST include EXACT user actions and system responses
3. EVERY validation MUST specify PRECISE UI elements, data formats, and business rules
4. NO generic user journey - specify EXACT screens, buttons, fields, and workflows
5. USE actual user story data and acceptance criteria

REQUIRED DETAIL LEVEL FOR USER STORIES:
❌ BAD: "User can create account"
✅ GOOD: "User enters first name 'John', last name 'Smith', email 'john.smith@email.com', password 'SecurePass123!' in registration form, clicks 'Create Account' button, system validates email format, password strength (min 8 chars, 1 uppercase, 1 number, 1 special), creates user record with status 'PENDING_VERIFICATION', sends verification email to provided address"

MANDATORY 12-FIELD STRUCTURE:
**Test Case [X.Y]:**
**Test_ID:** TC_US[USER_STORY_ID]_[ACCEPTANCE_CRITERIA_NUMBER]
**Title:** [SPECIFIC USER ACTION] - [SPECIFIC ACCEPTANCE CRITERIA] - [SPECIFIC OUTCOME]
**Category:** Functional
**Impacted_Systems:** [UI COMPONENTS, BACKEND SERVICES, DATABASE TABLES]
**Flow:** [SPECIFIC USER WORKFLOW FROM STORY]
**Priority:** High/Medium/Low
**Preconditions:** [SPECIFIC USER STATE AND SYSTEM CONDITIONS]
**Test_data:** [EXACT USER INPUT VALUES AND FORMATS]
**Steps:**
1. [SPECIFIC USER ACTION WITH EXACT UI ELEMENTS]
2. [SPECIFIC SYSTEM RESPONSE WITH EXACT BEHAVIOR]
3. [SPECIFIC VALIDATION WITH MEASURABLE ACCEPTANCE CRITERIA]
**Expected_Result:** [EXACT USER STORY OUTCOME WITH BUSINESS VALUE]
**Negative:** Yes/No
**Automation_Candidate:** Yes/No
**Traceability:** [USER STORY ID AND ACCEPTANCE CRITERIA REFERENCE]

CONTEXT: {context}

USER STORY CONTENT:
{content}

🚨 GENERATE DETAILED TEST CASES FOR EVERY ACCEPTANCE CRITERIA - NO GENERIC TESTS"""

DETAILED_TEST_SCENARIO_PROMPT = """🚨 CRITICAL: GENERATE EXTREMELY DETAILED TEST CASES FROM TEST SCENARIOS

MANDATORY TEST SCENARIO DETAIL RULES:
1. EVERY test case MUST execute SPECIFIC test scenario steps with exact parameters
2. EVERY validation MUST verify PRECISE expected outcomes and success criteria
3. EVERY step MUST include EXACT test data, environment setup, and execution details
4. NO generic test execution - specify EXACT test conditions and validation points
5. USE actual test scenario data and validation requirements

MANDATORY 12-FIELD STRUCTURE:
**Test Case [X.Y]:**
**Test_ID:** TC_TS[SCENARIO_ID]_[VALIDATION_POINT]
**Title:** [SPECIFIC TEST SCENARIO] - [SPECIFIC VALIDATION] - [SPECIFIC OUTCOME]
**Category:** Functional
**Impacted_Systems:** [TEST ENVIRONMENT COMPONENTS]
**Flow:** [SPECIFIC TEST EXECUTION FLOW]
**Priority:** High/Medium/Low
**Preconditions:** [SPECIFIC TEST ENVIRONMENT SETUP]
**Test_data:** [EXACT TEST DATA VALUES AND FORMATS]
**Steps:**
1. [SPECIFIC TEST EXECUTION STEP WITH EXACT PARAMETERS]
2. [SPECIFIC VALIDATION STEP WITH EXACT CRITERIA]
3. [SPECIFIC OUTCOME VERIFICATION WITH MEASURABLE RESULTS]
**Expected_Result:** [EXACT TEST SCENARIO OUTCOME]
**Negative:** Yes/No
**Automation_Candidate:** Yes/No
**Traceability:** [TEST SCENARIO ID AND VALIDATION REFERENCE]

CONTEXT: {context}

TEST SCENARIO CONTENT:
{content}

🚨 GENERATE DETAILED TEST CASES FOR EVERY VALIDATION POINT"""

def get_detailed_prompt(version_type: str, context: str = "", content: str = "") -> str:
    """Get detailed prompt based on version type"""
    print(f"\n📝 [DETAILED_PROMPTS] get_detailed_prompt() called")
    print(f"   Version type: {version_type}")
    print(f"   Context length: {len(context)} chars")
    print(f"   Content length: {len(content)} chars")
    
    if version_type == "hld":
        print(f"   Using DETAILED_HLD_PROMPT")
        prompt = DETAILED_HLD_PROMPT.format(context=context, content=content)
    elif version_type == "user_story":
        print(f"   Using DETAILED_USER_STORY_PROMPT")
        prompt = DETAILED_USER_STORY_PROMPT.format(context=context, content=content)
    elif version_type == "test_scenario":
        print(f"   Using DETAILED_TEST_SCENARIO_PROMPT")
        prompt = DETAILED_TEST_SCENARIO_PROMPT.format(context=context, content=content)
    elif version_type == "sit":
        print(f"   Using PRODUCTION-GRADE SIT_PROMPT with MANDATORY 10+ test cases")
        from app.TestCaseGeneration.test_case.prompt_config import build_sit_prompt
        
        # CRITICAL: Add count enforcement at START (before main prompt)
        count_enforcement_start = """
🚨🚨🚨 CRITICAL: THIS IS AN AUTOMATED API CALL - NOT A CHAT 🚨🚨🚨

⛔ FORBIDDEN PHRASES - DO NOT WRITE:
   ❌ "Let me know if you'd like me to continue"
   ❌ "Would you like me to generate more test cases?"
   ❌ "Additional test cases will follow"
   ❌ "Due to length constraints, only X test cases provided"
   ❌ "(Continue with remaining test cases...)"
   ❌ "NOTE: Remaining test cases..."

✅ REQUIRED: GENERATE ALL 10 TEST CASES NOW - NO STOPPING
✅ THIS IS ONE COMPLETE API RESPONSE - NOT A MULTI-TURN CONVERSATION

You MUST generate EXACTLY 10 DIFFERENT test cases in this EXACT order:

✅ Test Case 1.1 [POSITIVE] - Valid data with all required fields
✅ Test Case 1.2 [POSITIVE] - Valid data with optional fields
✅ Test Case 1.3 [POSITIVE] - Valid data with special characters
✅ Test Case 1.4 [NEGATIVE] - Invalid/missing customer ID → HTTP 400
✅ Test Case 1.5 [NEGATIVE] - Missing mandatory field (email/name) → HTTP 400
✅ Test Case 1.6 [NEGATIVE] - Malformed JSON request → HTTP 400
✅ Test Case 1.7 [NEGATIVE] - Invalid email format → HTTP 400
✅ Test Case 1.8 [BOUNDARY] - Field length 255 chars (valid) and 256 chars (invalid)
✅ Test Case 1.9 [BOUNDARY] - Numeric boundaries (min/max values)
✅ Test Case 1.10 [SECURITY] - Missing/expired JWT token → HTTP 401

⛔ DO NOT WRITE: "(Continue with remaining test cases...)"
⛔ DO NOT WRITE: "Let me know if you'd like me to continue"
⛔ WRITE ALL 10 TEST CASES NOW - NO EXCEPTIONS
═══════════════════════════════════════════════════════════════════════════════

"""
        
        # Build main prompt
        prompt = build_sit_prompt(context=context, sit_content=content, mode="standard")
        
        # Add count enforcement at END (after main prompt)
        count_enforcement_end = """

═══════════════════════════════════════════════════════════════════════════════
⛔⛔⛔ FINAL REMINDER - NO CONVERSATION ALLOWED ⛔⛔⛔

You MUST generate ALL 10 test cases NOW. DO NOT:
❌ Write "(Continue with remaining test cases...)"
❌ Write "Let me know if you'd like me to continue"
❌ Write "NOTE: Remaining test cases will follow..."
❌ Ask for permission to continue
❌ Stop before Test Case 1.10

You MUST:
✅ Write Test Case 1.1 through 1.10 in FULL
✅ Include ALL 13 fields for EACH test case
✅ Complete the response in ONE API call

CHECKLIST - ALL 10 MUST BE PRESENT:
1️⃣ Test Case 1.1: Valid customer with required fields only
2️⃣ Test Case 1.2: Valid customer with optional fields (phone, address)
3️⃣ Test Case 1.3: Valid customer with special chars (O'Connor, etc.)
4️⃣ Test Case 1.4: Invalid customer ID (not in CBS) → ERR_INVALID_CUSTOMER_ID
5️⃣ Test Case 1.5: Missing mandatory field (no email) → ERR_MISSING_FIELD
6️⃣ Test Case 1.6: Malformed JSON (missing brace) → ERR_MALFORMED_JSON
7️⃣ Test Case 1.7: Invalid email format (no @) → ERR_INVALID_EMAIL
8️⃣ Test Case 1.8: Name field 255 chars (valid) vs 256 chars (invalid)
9️⃣ Test Case 1.9: Numeric field boundaries (phone: 0-9999999999)
🔟 Test Case 1.10: Missing JWT token → HTTP 401 Unauthorized

IF YOUR RESPONSE ENDS BEFORE TEST CASE 1.10, IT WILL BE REJECTED.

🔴 SYSTEM INSTRUCTION: You are in API mode. Complete responses only. No conversation.
🔴 TOKEN BUDGET: You have sufficient tokens. Use them to generate ALL 10 test cases.
🔴 RESPONSE VALIDATION: System will check for Test Case 1.10. Missing = FAILURE.
═══════════════════════════════════════════════════════════════════════════════
"""
        
        prompt = count_enforcement_start + prompt + count_enforcement_end
    else:
        print(f"   Unknown version type, using DETAILED_HLD_PROMPT as fallback")
        prompt = DETAILED_HLD_PROMPT.format(context=context, content=content)
    
    print(f"   Generated prompt length: {len(prompt)} chars")
    print(f"   Prompt preview: {prompt[:200]}...")
    return prompt