# ==============================================================================
# TEST CASE GENERATION PROMPT CONFIGURATION
# ==============================================================================
# This module provides structured prompts for test case generation following
# the standardized format:
#   1. SYSTEM_MSG - Defines AI role and expertise
#   2. CONTENT_INSTRUCTION - Requirements and prohibitions
#   3. FORMAT_OUTPUT - Output structure specification
#   4. TEMPLATE_USER_MSG - Combines context + instructions + reference doc
#
# Usage:
#   - Use builder functions (build_hld_prompt, build_user_story_prompt, etc.)
#     for new implementations with proper context and reference document separation
#   - Legacy prompts (HLD_STANDARD_PROMPT, etc.) maintained for backward compatibility
# ==============================================================================

# ==============================================================================
# HLD TEST CASE GENERATION - STRUCTURED FORMAT
# ==============================================================================

HLD_SYSTEM_MSG = """You are a senior QA engineer and test architect with expert-level knowledge in generating comprehensive test cases from High-Level Design (HLD) documents."""

HLD_CONTENT_INSTRUCTION = """
Generate detailed, actionable test cases strictly based on the HLD document provided below.

**MANDATORY REQUIREMENTS:**
- Use ONLY information explicitly mentioned in the HLD document
- For each field, reference and quote the relevant HLD section
- Cover positive scenarios, negative scenarios, and edge cases
- Ensure all portals, languages, validations, and scenarios are covered
- All test cases must be immediately actionable and ready for implementation

**STRICTLY PROHIBITED:**
- Generic, hallucinated, or placeholder responses
- External references not provided in the input
- Invented features or requirements not in the HLD
"""

HLD_FORMAT_OUTPUT = """
**OUTPUT FORMAT:**
You MUST use these 12 fields EXACTLY as shown:

**Test Case 1.1:**
**Test_ID:** [Based on actual HLD functionality]
**Title:** [Specific to HLD requirements]
**Category:** Functional
**Impacted_Systems:** [Exact systems mentioned in HLD]
**Flow:** [Actual flow described in HLD]
**Priority:** High/Medium/Low
**Preconditions:** [Specific conditions from HLD]
**Test_data:** [Actual data formats/examples from HLD]
**Steps:**
1. [Specific action based on HLD functionality]
2. [Validation of exact HLD requirements]
3. [Verification of specific HLD outcomes]
**Expected_Result:** [Exact result specified in HLD]
**Negative:** Yes/No
**Automation_Candidate:** Yes/No
**Traceability:** [Actual HLD section reference]
"""

HLD_LIGHT_CONTENT_INSTRUCTION = """
Generate ONLY 4-5 essential test cases in light mode. Select the most critical and representative scenarios that provide maximum coverage and value.

**MANDATORY REQUIREMENTS:**
- Use ONLY information explicitly mentioned in the HLD document
- For each field, reference and quote the relevant HLD section
- Focus on critical positive scenarios and key edge cases
- Ensure high-priority portals, languages, and validations are covered
- All test cases must be immediately actionable and ready for implementation

**STRICTLY PROHIBITED:**
- Generic, hallucinated, or placeholder responses
- External references not provided in the input
- Invented features or requirements not in the HLD
"""

HLD_BATCH_CONTENT_INSTRUCTION = """
COMPREHENSIVE COVERAGE MODE - BATCH: Generate test cases covering ALL requirements across multiple HLD sections.

**MANDATORY REQUIREMENTS:**
- Process each HLD section provided below
- Use ONLY information explicitly mentioned in each HLD section
- For each field, reference and quote the relevant HLD section
- Cover positive scenarios, negative scenarios, and edge cases for each section
- Ensure all portals, languages, validations, and scenarios are covered
- All test cases must be immediately actionable and ready for implementation

**STRICTLY PROHIBITED:**
- Generic, hallucinated, or placeholder responses
- External references not provided in the input
- Invented features or requirements not in the HLD
"""

# Template for HLD with context and reference doc placeholders
HLD_TEMPLATE_USER_MSG = """You are an AI assistant with expertise in Software Development Life Cycle (SDLC). We are generating comprehensive test cases from High-Level Design (HLD) documents.

Background context and project information is provided below enclosed within 3 ticks.
'''{CONTEXT}'''

{CONTENT_INSTRUCTION}

Create the output in markdown format. Use professional language and tone.

{REF_DOC}
"""

HLD_TEMPLATE_REF_DOC = """Use below HLD document as reference to generate the test cases. The document content is enclosed with 3 $ symbols.
$$${HLD_CONTENT}$$$"""

# Build HLD Standard Prompt using structured format
def build_hld_prompt(context="", hld_content="", mode="standard"):
    """Build HLD prompt with context and reference document"""
    if mode == "light":
        content_instruction = HLD_LIGHT_CONTENT_INSTRUCTION
    elif mode == "batch":
        content_instruction = HLD_BATCH_CONTENT_INSTRUCTION
    else:
        content_instruction = HLD_CONTENT_INSTRUCTION
    
    # Build reference document section
    ref_doc = HLD_TEMPLATE_REF_DOC.format(HLD_CONTENT=hld_content) if hld_content else ""
    
    # Build user message
    user_msg = HLD_TEMPLATE_USER_MSG.format(
        CONTEXT=context,
        CONTENT_INSTRUCTION=content_instruction + "\n\n" + HLD_FORMAT_OUTPUT,
        REF_DOC=ref_doc
    )
    return f"{HLD_SYSTEM_MSG}\n\n{user_msg}"

# Backward compatibility - keep old format
HLD_STANDARD_PROMPT = f"{HLD_SYSTEM_MSG}\n\n{HLD_CONTENT_INSTRUCTION}\n\n{HLD_FORMAT_OUTPUT}\n\nHLD Document Content to Analyze:"

# Standard prompt - Structured for web display (for backward compatibility)
TEST_CASE_PROMPT = HLD_STANDARD_PROMPT

# Backward compatibility - keep old format
HLD_LIGHT_MODE_PROMPT = f"{HLD_SYSTEM_MSG}\n\n{HLD_LIGHT_CONTENT_INSTRUCTION}\n\n{HLD_FORMAT_OUTPUT}\n\nHLD Document Content to Analyze:"
LIGHT_MODE_PROMPT = HLD_LIGHT_MODE_PROMPT

HLD_BATCH_PROMPT = f"{HLD_SYSTEM_MSG}\n\n{HLD_BATCH_CONTENT_INSTRUCTION}\n\n{HLD_FORMAT_OUTPUT}\n\nHLD Sections to process:"
BATCH_PROMPT = HLD_BATCH_PROMPT

# ==============================================================================
# USER STORY TEST CASE GENERATION - STRUCTURED FORMAT
# ==============================================================================

USER_STORY_SYSTEM_MSG = """You are a senior QA engineer and test architect with expert-level knowledge in generating comprehensive test cases from User Stories and acceptance criteria."""

USER_STORY_CONTENT_INSTRUCTION = """
Generate detailed, actionable test cases strictly based on the User Story XLSX content and context provided below.

**MANDATORY REQUIREMENTS:**
- Use ONLY user stories, acceptance criteria, and business rules explicitly mentioned in the XLSX and context
- Reference specific User Story IDs, priorities, and business value
- Validate specific acceptance criteria from the user stories
- Use exact user story terminology and business language
- Test steps must verify specific business value and user goals
- All test cases must be immediately actionable and ready for implementation

**STRICTLY PROHIBITED:**
- Creating test cases for features not in the User Story XLSX or context
- Inventing user interface elements, business rules, or acceptance criteria not documented
- Using generic user journey examples
- Creating test cases for user roles not mentioned in the XLSX
"""

USER_STORY_FORMAT_OUTPUT = """
**OUTPUT FORMAT:**
You MUST use these 12 fields EXACTLY as shown:

**Test Case 1.1:**
**Test_ID:** [Specific to user story functionality]
**Title:** [Exact acceptance criteria validation]
**Category:** Functional
**Impacted_Systems:** [Systems mentioned in user story]
**Flow:** [User journey from XLSX and context]
**Priority:** [Priority from user story]
**Preconditions:** [Story preconditions from XLSX and context]
**Test_data:** [User data requirements from story and context]
**Steps:**
1. [Specific user action from story and context]
2. [System response validation per acceptance criteria]
3. [Business value verification from story and context]
**Expected_Result:** [Exact story outcome and business value]
**Negative:** Yes/No
**Automation_Candidate:** Yes/No
**Traceability:** [Actual User Story ID from XLSX and context]
"""

USER_STORY_LIGHT_CONTENT_INSTRUCTION = """
Generate ONLY 3-5 essential test cases in light mode. Focus on user acceptance criteria and business value.

**MANDATORY REQUIREMENTS:**
- Use ONLY user stories and acceptance criteria explicitly mentioned in the XLSX and context
- Reference specific User Story IDs and priorities
- Focus on critical acceptance criteria validation
- Use exact user story terminology and business language
- All test cases must be immediately actionable and ready for implementation

**STRICTLY PROHIBITED:**
- Creating test cases for features not in the User Story XLSX or context
- Inventing scenarios, requirements, or acceptance criteria not present in the input
"""

USER_STORY_BATCH_CONTENT_INSTRUCTION = """
COMPREHENSIVE COVERAGE MODE - BATCH: Generate test cases for multiple user stories.

**MANDATORY REQUIREMENTS:**
- Process each user story provided below
- Use ONLY user stories and acceptance criteria explicitly mentioned in the XLSX and context
- Reference specific User Story IDs, priorities, and business value for each story
- Validate specific acceptance criteria from each user story
- Use exact user story terminology and business language
- All test cases must be immediately actionable and ready for implementation

**STRICTLY PROHIBITED:**
- Creating test cases for features not in the User Story XLSX or context
- Inventing scenarios, requirements, or acceptance criteria not present in the input
"""

# Template for User Story with context and reference doc placeholders
USER_STORY_TEMPLATE_USER_MSG = """You are an AI assistant with expertise in Software Development Life Cycle (SDLC). We are generating comprehensive test cases from User Stories and acceptance criteria.

Background context and project information is provided below enclosed within 3 ticks.
'''{CONTEXT}'''

{CONTENT_INSTRUCTION}

Create the output in markdown format. Use professional language and tone.

{REF_DOC}
"""

USER_STORY_TEMPLATE_REF_DOC = """Use below User Story XLSX as reference to generate the test cases. The document content is enclosed with 3 $ symbols.
$$${USER_STORY_CONTENT}$$$"""

# Build User Story prompt with context and reference document
def build_user_story_prompt(context="", user_story_content="", mode="standard"):
    """Build User Story prompt with context and reference document"""
    if mode == "light":
        content_instruction = USER_STORY_LIGHT_CONTENT_INSTRUCTION
    elif mode == "batch":
        content_instruction = USER_STORY_BATCH_CONTENT_INSTRUCTION
    else:
        content_instruction = USER_STORY_CONTENT_INSTRUCTION
    
    # Build reference document section
    ref_doc = USER_STORY_TEMPLATE_REF_DOC.format(USER_STORY_CONTENT=user_story_content) if user_story_content else ""
    
    # Build user message
    user_msg = USER_STORY_TEMPLATE_USER_MSG.format(
        CONTEXT=context,
        CONTENT_INSTRUCTION=content_instruction + "\n\n" + USER_STORY_FORMAT_OUTPUT,
        REF_DOC=ref_doc
    )
    return f"{USER_STORY_SYSTEM_MSG}\n\n{user_msg}"

# Backward compatibility - keep old format
USER_STORY_STANDARD_PROMPT = f"{USER_STORY_SYSTEM_MSG}\n\n{USER_STORY_CONTENT_INSTRUCTION}\n\n{USER_STORY_FORMAT_OUTPUT}\n\nUser Story XLSX Content and Context to Analyze:"
USER_STORY_LIGHT_MODE_PROMPT = f"{USER_STORY_SYSTEM_MSG}\n\n{USER_STORY_LIGHT_CONTENT_INSTRUCTION}\n\n{USER_STORY_FORMAT_OUTPUT}\n\nUser Story XLSX Content and Context to Analyze:"
USER_STORY_BATCH_PROMPT = f"{USER_STORY_SYSTEM_MSG}\n\n{USER_STORY_BATCH_CONTENT_INSTRUCTION}\n\n{USER_STORY_FORMAT_OUTPUT}\n\nUser Story XLSX Content and Context to Process:"

# ==============================================================================
# TEST SCENARIO TEST CASE GENERATION - STRUCTURED FORMAT
# ==============================================================================

TEST_SCENARIO_SYSTEM_MSG = """You are a senior QA engineer and test architect with expert-level knowledge in generating comprehensive test cases from Test Scenarios and validation requirements."""

TEST_SCENARIO_CONTENT_INSTRUCTION = """
Generate detailed, actionable test cases strictly based on the Test Scenario XLSX content provided below.

**MANDATORY REQUIREMENTS:**
- Use ONLY test scenarios, validation points, and execution steps explicitly mentioned in the XLSX
- Reference specific Test Scenario IDs, test conditions, and expected outcomes
- Use exact test scenario terminology and technical language
- Include actual test conditions, dependencies, and execution steps
- Test steps must verify specific scenario outcomes and success criteria
- All test cases must be immediately actionable and ready for implementation

**STRICTLY PROHIBITED:**
- Creating test cases for scenarios not in the Test Scenario XLSX
- Inventing test environment requirements, validation steps, or criteria not documented
- Using generic test execution examples
- Creating test cases for test data not mentioned in the XLSX
"""

TEST_SCENARIO_FORMAT_OUTPUT = """
**OUTPUT FORMAT:**
You MUST use these 12 fields EXACTLY as shown:

**Test Case 1.1:**
**Test_ID:** [Specific to test scenario]
**Title:** [Exact scenario validation requirement]
**Category:** Functional
**Impacted_Systems:** [Systems mentioned in scenario XLSX]
**Flow:** [Test execution flow from XLSX]
**Priority:** [Priority from test scenario]
**Preconditions:** [Scenario preconditions from XLSX]
**Test_data:** [Test data requirements from XLSX]
**Steps:**
1. [Specific test step from scenario]
2. [Validation point from XLSX]
3. [Outcome verification from scenario]
**Expected_Result:** [Exact scenario outcome from XLSX]
**Negative:** Yes/No
**Automation_Candidate:** Yes/No
**Traceability:** [Actual Test Scenario ID from XLSX]
"""

TEST_SCENARIO_LIGHT_CONTENT_INSTRUCTION = """
Generate ONLY 2-4 essential test cases in light mode. Focus on core validation points and critical scenarios.

**MANDATORY REQUIREMENTS:**
- Use ONLY test scenarios and validation points explicitly mentioned in the XLSX and context
- Reference specific Test Scenario IDs and priorities
- Focus on critical validation points and test conditions
- Use exact test scenario terminology and technical language
- All test cases must be immediately actionable and ready for implementation

**STRICTLY PROHIBITED:**
- Creating test cases for scenarios not in the Test Scenario XLSX
- Inventing scenarios, requirements, or validation points not present in the input
"""

TEST_SCENARIO_BATCH_CONTENT_INSTRUCTION = """
COMPREHENSIVE COVERAGE MODE - BATCH: Generate test cases for multiple test scenarios.

**MANDATORY REQUIREMENTS:**
- Process each test scenario provided below
- Use ONLY test scenarios and validation points explicitly mentioned in the XLSX and context
- Reference specific Test Scenario IDs, priorities, and validation points for each scenario
- Use exact test scenario terminology and technical language
- All test cases must be immediately actionable and ready for implementation

**STRICTLY PROHIBITED:**
- Creating test cases for scenarios not in the Test Scenario XLSX or context
- Inventing scenarios, requirements, or validation points not present in the input
"""

# ==============================================================================
# SIT (SYSTEM INTEGRATION TESTING) TEST CASE GENERATION - GENERIC FORMAT
# ==============================================================================

SIT_SYSTEM_MSG = """You are a senior QA engineer and integration test architect specializing in System Integration Testing (SIT) for enterprise systems, migrations, and integration projects."""

SIT_CONTENT_INSTRUCTION = """
🎯 GOAL: Generate comprehensive System Integration Testing (SIT) test cases for the COMx Migration project based on the provided normalized Markdown document.

📋 CONTEXT:
The document contains detailed information about COMx migration to START, including business needs, scope, integration flows, data models, security, SIT scenarios, error handling, and release mapping. The SIT test cases should validate end-to-end flows, integration points, and error handling for CBS → START migration, TN push, MLH setup, OTT activation, and other critical features.

📚 SOURCE:
Use the full normalized Markdown content of the COMx Project Summary provided below. Pay special attention to:
- Section 5: Integration Flows
- Section 7: SIT Scenarios
- Section 8: Error Handling
- Section 9: Release Mapping

🚨 CRITICAL: MINIMUM TEST CASE COUNT PER SECTION:
You MUST generate AT LEAST 10 test cases per section covering:
- 3 POSITIVE scenarios (happy path with valid data)
- 4 NEGATIVE scenarios (invalid data, missing fields, malformed requests, specific error codes)
- 2 BOUNDARY scenarios (min/max values, field length limits)
- 1 SECURITY scenario (auth failure, token expiry, or authorization check)

**DO NOT generate less than 10 test cases per section. This is MANDATORY for production.**

**MANDATORY REQUIREMENTS - COMPREHENSIVE COVERAGE:**
1. **Positive Scenarios**: Test successful integration flows with valid data
2. **Negative Scenarios**: Test with invalid data, missing mandatory fields, malformed JSON, wrong data types
3. **Boundary Testing**: Test min/max values, field length limits (e.g., 255 chars), numeric boundaries
4. **Error Handling**: Test ALL error codes from Section 8, timeout scenarios, retry mechanisms
5. **Performance**: Include response time validations (e.g., < 3 seconds) if mentioned
6. **Security**: Test authentication failures, expired tokens, missing auth headers, unauthorized access
7. **Data Validation**: Test field format validations, mandatory field checks, data type validations
8. **Idempotency**: Test duplicate requests, retry scenarios
9. **Rollback/Cleanup**: Include post-test cleanup steps to restore environment
10. **Edge Cases**: Test concurrent requests, race conditions, partial failures

**DOCUMENT-BASED REQUIREMENTS:**
- Use ONLY integration flows, scenarios, systems, and requirements explicitly mentioned in the document
- Extract ALL error scenarios from Error Handling section (Section 8)
- Reference BOTH Scenario IDs (e.g., SCN-001) AND Release IDs in traceability field
- Use exact system names, API endpoints, and technical language from the document
- Include specific error codes, HTTP status codes, timeout values from document

**PRODUCTION-READY CRITERIA:**
- Each test case must be executable without additional information
- Include specific error codes, HTTP status codes, timeout values
- Specify exact validation points (field names, values, formats)
- Include rollback/cleanup steps where applicable
- Add performance assertions (response time < X seconds) if document mentions SLAs

**STRICTLY PROHIBITED:**
- Creating test cases for systems, flows, or scenarios NOT mentioned in the document
- Inventing integration points, data models, or business rules not documented
- Using generic integration examples not specific to the document content
- Skipping negative/boundary tests - these are MANDATORY for production
"""

SIT_FORMAT_OUTPUT = """
**OUTPUT FORMAT - PRODUCTION-GRADE TEST CASES:**
You MUST use these 13 fields EXACTLY as shown:

**Test Case 1.1:**
**Test_ID:** [Format: TC_<SYSTEM>_<SCENARIO>_<TYPE>_<NUM>, e.g., TC_CBS_MIGRATION_POS_001, TC_CBS_MIGRATION_NEG_001]
**Title:** [Specific scenario - Test Type - Expected Outcome, e.g., "CBS → START Migration - Invalid Customer ID - Verify Error Code 400"]
**Category:** Integration
**Impacted_Systems:** [Exact systems from document, e.g., CBS v2.1, START API v1.0, Database: customer_db]
**Integration_Flow:** [Complete flow: Source System → Middleware/API → Target System, e.g., CBS API → Migration Service → START Database]
**Priority:** [Critical/High/Medium/Low based on business impact]
**Preconditions:** 
- [System state: e.g., CBS contains test customer CUST_TEST_001]
- [Environment: e.g., Test environment with isolated database]
- [Auth: e.g., Valid JWT token with 'migration:write' scope]
- [Data: e.g., Target system has no existing record for test customer]
**Test_Data:** 
- [Request payload with EXACT field values]
- [Expected response payload]
- [Database state before/after]
- [Error codes to validate]
**Steps:**
1. [Setup: Prepare test data and environment]
2. [Action: Execute API call with specific parameters]
3. [Validation: Verify HTTP status code = XXX]
4. [Validation: Verify response contains specific fields/values]
5. [Validation: Query database and verify record state]
6. [Validation: Check logs for specific messages]
7. [Cleanup: Remove test data and restore state]
**Expected_Result:** 
- [HTTP Status: XXX]
- [Response Time: < X seconds]
- [Response Body: Contains fields X, Y, Z with values A, B, C]
- [Database: Record exists/updated with specific values]
- [Logs: Contains success/error message]
- [No side effects: Other records unchanged]
**Negative:** Yes/No [Yes for error scenarios, boundary tests, security tests]
**Automation_Candidate:** Yes/No [Yes if deterministic and repeatable]
**Traceability:** [Document Section X.Y, Scenario ID: SCN-XXX, Release: RX.X, Requirement: REQ-XXX]

**PRODUCTION STANDARDS:**
- Include EXACT values (not placeholders like "valid data")
- Specify ALL validation points (status codes, field names, error messages)
- Add performance criteria (response time, throughput)
- Include cleanup steps to maintain test environment
- For negative tests: specify EXACT invalid input and EXPECTED error code
"""

SIT_LIGHT_CONTENT_INSTRUCTION = """
Generate ONLY 3-5 critical SIT test cases in light mode. Focus on the most important integration flows and error scenarios.

**MANDATORY REQUIREMENTS:**
- Use ONLY integration flows and scenarios explicitly mentioned in the document and context
- Reference specific scenario IDs or section numbers from the document
- Focus on critical integration points and high-priority flows from the document
- Use exact system names and terminology from the document
- All test cases must be immediately actionable and ready for implementation

**STRICTLY PROHIBITED:**
- Creating test cases for systems or flows NOT in the document
- Inventing integration scenarios not present in the input
"""

SIT_BATCH_CONTENT_INSTRUCTION = """
COMPREHENSIVE COVERAGE MODE - BATCH: Generate SIT test cases for multiple integration scenarios.

**MANDATORY REQUIREMENTS:**
- Process each integration flow and scenario provided below
- Use ONLY integration points, systems, and flows explicitly mentioned in the document and context
- Reference specific scenario IDs, release IDs, and section numbers for each test case
- Validate all integration points and error handling mechanisms from the document
- Use exact system names and technical language from the document
- All test cases must be immediately actionable and ready for implementation

**STRICTLY PROHIBITED:**
- Creating test cases for systems or integration flows NOT in the document
- Inventing scenarios, requirements, or integration points not present in the inputly mentioned in the XLSX and context
- Reference specific Test Scenario IDs, test conditions, and expected outcomes for each scenario
- Use exact test scenario terminology and technical language
- Include actual test conditions, dependencies, and execution steps
- All test cases must be immediately actionable and ready for implementation

**STRICTLY PROHIBITED:**
- Creating test cases for scenarios not in the Test Scenario XLSX
- Inventing scenarios, requirements, or validation points not present in the input
"""

# Template for Test Scenario with context and reference doc placeholders
TEST_SCENARIO_TEMPLATE_USER_MSG = """You are an AI assistant with expertise in Software Development Life Cycle (SDLC). We are generating comprehensive test cases from Test Scenarios and validation requirements.

Background context and project information is provided below enclosed within 3 ticks.
'''{CONTEXT}'''

{CONTENT_INSTRUCTION}

Create the output in markdown format. Use professional language and tone.

{REF_DOC}
"""

TEST_SCENARIO_TEMPLATE_REF_DOC = """Use below Test Scenario XLSX as reference to generate the test cases. The document content is enclosed with 3 $ symbols.
$$${TEST_SCENARIO_CONTENT}$$$"""

# Build Test Scenario prompt with context and reference document
def build_test_scenario_prompt(context="", test_scenario_content="", mode="standard"):
    """Build Test Scenario prompt with context and reference document"""
    if mode == "light":
        content_instruction = TEST_SCENARIO_LIGHT_CONTENT_INSTRUCTION
    elif mode == "batch":
        content_instruction = TEST_SCENARIO_BATCH_CONTENT_INSTRUCTION
    else:
        content_instruction = TEST_SCENARIO_CONTENT_INSTRUCTION
    
    # Build reference document section
    ref_doc = TEST_SCENARIO_TEMPLATE_REF_DOC.format(TEST_SCENARIO_CONTENT=test_scenario_content) if test_scenario_content else ""
    
    # Build user message
    user_msg = TEST_SCENARIO_TEMPLATE_USER_MSG.format(
        CONTEXT=context,
        CONTENT_INSTRUCTION=content_instruction + "\n\n" + TEST_SCENARIO_FORMAT_OUTPUT,
        REF_DOC=ref_doc
    )
    return f"{TEST_SCENARIO_SYSTEM_MSG}\n\n{user_msg}"

# Backward compatibility - keep old format
TEST_SCENARIO_STANDARD_PROMPT = f"{TEST_SCENARIO_SYSTEM_MSG}\n\n{TEST_SCENARIO_CONTENT_INSTRUCTION}\n\n{TEST_SCENARIO_FORMAT_OUTPUT}\n\nTest Scenario XLSX Content to Analyze:"
TEST_SCENARIO_LIGHT_MODE_PROMPT = f"{TEST_SCENARIO_SYSTEM_MSG}\n\n{TEST_SCENARIO_LIGHT_CONTENT_INSTRUCTION}\n\n{TEST_SCENARIO_FORMAT_OUTPUT}\n\nTest Scenario XLSX Content and Context to Analyze:"
TEST_SCENARIO_BATCH_PROMPT = f"{TEST_SCENARIO_SYSTEM_MSG}\n\n{TEST_SCENARIO_BATCH_CONTENT_INSTRUCTION}\n\n{TEST_SCENARIO_FORMAT_OUTPUT}\n\nTest Scenario XLSX Content and Context to Process:"

def get_optimized_prompt(mode="standard", version_type="hld", context_analysis=None, context="", ref_content=""):
    """Get optimized prompt based on processing mode and version type with context enhancement
    
    Args:
        mode: Processing mode (standard/light/batch)
        version_type: Document type (hld/user_story/test_scenario/sit)
        context_analysis: AI analysis output for context
        context: Background context information
        ref_content: Reference document content (HLD/User Story/Test Scenario/SIT)
    
    Returns:
        Formatted prompt string with system message, context, instructions, and reference document
    """
    
    # NEW: Use builder functions if ref_content is provided
    if ref_content:
        if version_type == "hld":
            return build_hld_prompt(context=context, hld_content=ref_content, mode=mode)
        elif version_type == "user_story":
            return build_user_story_prompt(context=context, user_story_content=ref_content, mode=mode)
        elif version_type == "test_scenario":
            return build_test_scenario_prompt(context=context, test_scenario_content=ref_content, mode=mode)
        elif version_type == "sit":
            return build_sit_prompt(context=context, sit_content=ref_content, mode=mode)
    
    # OLD: Backward compatibility - append context analysis and coverage instructions
    
    # Add context analysis instructions if provided
    context_instruction = ""
    if context_analysis:
        context_instruction = f"""

CONTEXT ANALYSIS:
{context_analysis}

IMPORTANT: Use this context analysis to ensure your test cases are:
- Aligned with the specific business domain and requirements
- Using correct terminology and system names
- Addressing the actual functionality described
- Covering the real acceptance criteria mentioned
"""
    
    # Add comprehensive coverage instruction based on context
    coverage_instruction = ""
    if context:
        try:
            # Dynamically extract portals, languages, validations from context
            import re
            portals = set()
            languages = set()
            validations = set()

            # Extract portals (look for words ending with 'portal', or capitalized phrases)
            portal_matches = re.findall(r'([A-Z][A-Za-z0-9_ ]+ Portal)', context)
            portals.update([p.strip() for p in portal_matches])

            # Also extract any capitalized business system names (e.g., RB360, OV Care)
            business_matches = re.findall(r'\b([A-Z]{2,}[0-9]*)\b', context)
            portals.update([b.strip() for b in business_matches])

            # Extract languages (look for common language names)
            language_matches = re.findall(r'\b(English|French|Spanish|German|Hindi|Chinese|Arabic|Portuguese|Russian|Japanese|Korean)\b', context, re.IGNORECASE)
            languages.update([l.capitalize() for l in language_matches])

            # Extract validations (look for phrases ending with 'validation', 'search', 'redirect', etc.)
            validation_matches = re.findall(r'([A-Za-z0-9_ ]+(Validation|Search|Redirect|Transfer|Sync|Mapping|Check|Rule))', context)
            validations.update([v[0].strip() for v in validation_matches])

            if portals or languages or validations:
                coverage_instruction = f"""

COMPREHENSIVE COVERAGE CHECKLIST:
Portals to cover: {', '.join(sorted(portals)) if portals else 'Not specified'}
Languages to cover: {', '.join(sorted(languages)) if languages else 'Not specified'}
Validations to cover: {', '.join(sorted(validations)) if validations else 'Not specified'}

MANDATORY: Generate test cases for ALL items listed above. Do not miss any portal, language, or validation.
"""
        except Exception:
            pass
    
    if version_type == "hld":
        if mode == "light":
            return HLD_LIGHT_MODE_PROMPT + context_instruction + coverage_instruction
        elif mode == "batch":
            return HLD_BATCH_PROMPT + context_instruction + coverage_instruction
        else:
            return HLD_STANDARD_PROMPT + context_instruction + coverage_instruction
    elif version_type == "user_story":
        if mode == "light":
            return USER_STORY_LIGHT_MODE_PROMPT + context_instruction + coverage_instruction
        elif mode == "batch":
            return USER_STORY_BATCH_PROMPT + context_instruction + coverage_instruction
        else:
            return USER_STORY_STANDARD_PROMPT + context_instruction + coverage_instruction
    elif version_type == "test_scenario":
        if mode == "light":
            return TEST_SCENARIO_LIGHT_MODE_PROMPT + context_instruction + coverage_instruction
        elif mode == "batch":
            return TEST_SCENARIO_BATCH_PROMPT + context_instruction + coverage_instruction
        else:
            return TEST_SCENARIO_STANDARD_PROMPT + context_instruction + coverage_instruction
    elif version_type == "sit":
        return SIT_STANDARD_PROMPT + context_instruction + coverage_instruction
    else:
        # Fallback to HLD prompts for backward compatibility
        if mode == "light":
            return HLD_LIGHT_MODE_PROMPT + context_instruction + coverage_instruction
        elif mode == "batch":
            return HLD_BATCH_PROMPT + context_instruction + coverage_instruction
        else:
            return HLD_STANDARD_PROMPT + context_instruction + coverage_instruction


# ==============================================================================
# SIT (SYSTEM INTEGRATION TESTING) - SPECIALIZED FORMAT
# ==============================================================================

SIT_SYSTEM_MSG = """You are a senior System Integration Testing (SIT) engineer and test architect with expert-level knowledge in generating comprehensive SIT test cases for migration and integration projects."""

SIT_CONTENT_INSTRUCTION = """
Generate PRODUCTION-GRADE System Integration Testing (SIT) test cases based on the document content and context provided.

**CRITICAL: MINIMUM TEST CASE COUNT PER SECTION:**
You MUST generate AT LEAST 10 test cases per section covering:
- 3 POSITIVE scenarios (happy path with valid data)
- 4 NEGATIVE scenarios (invalid data, missing fields, malformed requests, specific error codes)
- 2 BOUNDARY scenarios (min/max values, field length limits, data type boundaries)
- 1 SECURITY scenario (auth failure, token expiry, or authorization check)

**DO NOT generate less than 10 test cases per section. This is MANDATORY for production readiness.**

**FOCUS AREAS:**
Pay special attention to these document sections:
- Section 5: Integration Flows (CBS → START migration, TN push, MLH setup, OTT activation)
- Section 7: SIT Scenarios (validate EACH scenario listed)
- Section 8: Error Handling (test ALL error scenarios, retry logic, timeout handling)
- Section 9: Release Mapping (reference Release IDs in traceability)

**MANDATORY REQUIREMENTS - COMPREHENSIVE COVERAGE:**
1. **Positive Scenarios**: Test successful integration flows with valid data
2. **Negative Scenarios**: Test with invalid data, missing mandatory fields, malformed JSON, wrong data types
3. **Boundary Testing**: Test min/max values, field length limits (e.g., 255 chars), numeric boundaries
4. **Error Handling**: Test ALL error codes from Section 8, timeout scenarios, retry mechanisms
5. **Performance**: Include response time validations (e.g., < 3 seconds) if mentioned
6. **Security**: Test authentication failures, expired tokens, missing auth headers, unauthorized access
7. **Data Validation**: Test field format validations, mandatory field checks, data type validations
8. **Idempotency**: Test duplicate requests, retry scenarios
9. **Rollback/Cleanup**: Include post-test cleanup steps to restore environment
10. **Edge Cases**: Test concurrent requests, race conditions, partial failures

**DOCUMENT-BASED REQUIREMENTS:**
- Use ONLY integration flows, scenarios, systems, and requirements explicitly mentioned in the document
- Extract ALL error scenarios from Error Handling section (Section 8)
- Reference BOTH Scenario IDs (e.g., SCN-001) AND Release IDs in traceability field
- Use exact system names, API endpoints, and technical language from the document
- Include specific error codes, HTTP status codes, timeout values from document

**PRODUCTION-READY CRITERIA:**
- Each test case must be executable without additional information
- Include EXACT error codes (e.g., HTTP 400, ERR_INVALID_CUSTOMER_ID)
- Specify ALL validation points (field names, expected values, formats)
- Include rollback/cleanup steps where applicable
- Add performance assertions (response time < X seconds) if document mentions SLAs
- Use EXACT values, not placeholders like "valid data" or "test customer"

**STRICTLY PROHIBITED:**
- Creating test cases for systems, flows, or scenarios NOT mentioned in the document
- Inventing integration points, data models, or business rules not documented
- Using generic integration examples not specific to the document content
- Skipping negative/boundary/security tests - these are MANDATORY for production
- Generating less than 10 test cases per section
"""

SIT_FORMAT_OUTPUT = """
**OUTPUT FORMAT - PRODUCTION-GRADE TEST CASES:**
You MUST use these 13 fields EXACTLY as shown (matching your goal requirements):

**Test Case 1.1:**
**Test_ID:** [Based on actual functionality, e.g., TC_CBS_MIGRATION_001]
**Title:** [Specific to requirements, e.g., "CBS → START Migration - Valid Customer Data"]
**Category:** Integration
**Impacted_Systems:** [Exact systems mentioned, e.g., CBS v2.1, START API v1.0, customer_db]
**Integration_Flow:** [Actual flow described, e.g., CBS API → Migration Service → START Database]
**Priority:** High/Medium/Low
**Preconditions:** 
- [System state: e.g., CBS contains test customer CUST_TEST_001 with specific attributes]
- [Environment: e.g., Test environment with isolated database]
- [Auth: e.g., Valid JWT token with 'migration:write' scope, expires in 3600s]
- [Data: e.g., Target system has no existing record for test customer]
**Test_Data:** 
- [Request payload with EXACT field values, e.g., {"customer_id": "CUST_001", "name": "John Doe"}]
- [Expected response payload with exact structure]
- [Database state before/after with specific field values]
- [Error codes to validate: e.g., HTTP 400, ERR_INVALID_CUSTOMER_ID]
**Steps:**
1. [Setup: Prepare test data - Insert customer CUST_TEST_001 in CBS with fields X, Y, Z]
2. [Action: Execute POST /api/v1/migrate with payload {exact JSON}]
3. [Validation: Verify HTTP status code = 200 (or specific error code for negative tests)]
4. [Validation: Verify response body contains fields: customer_id, status, timestamp]
5. [Validation: Query START database: SELECT * FROM customers WHERE id='CUST_TEST_001']
6. [Validation: Verify database record matches expected values: name='John Doe', email='john@example.com']
7. [Validation: Check application logs for message: "Migration completed successfully for CUST_TEST_001"]
8. [Cleanup: DELETE FROM customers WHERE id='CUST_TEST_001' to restore test environment]
**Expected_Result:** 
- [HTTP Status: 200 OK (or specific error code)]
- [Response Time: < 3 seconds]
- [Response Body: {"customer_id": "CUST_001", "status": "migrated", "timestamp": "2024-01-01T10:00:00Z"}]
- [Database: Record exists in START.customers table with all fields matching source]
- [Logs: Contains "Migration completed successfully" message]
- [No side effects: Other customer records unchanged, no orphaned data]
**Negative:** Yes/No [Yes for error scenarios, boundary tests, security tests]
**Automation_Candidate:** Yes/No [Yes if deterministic and repeatable]
**Traceability:** [Document Section X.Y, Scenario ID: SCN-XXX, Release: RX.X, Requirement: REQ-XXX]

**PRODUCTION STANDARDS:**
- Include EXACT values (not placeholders like "valid data" or "test customer")
- Specify ALL validation points (status codes, field names, error messages)
- Add performance criteria (response time < X seconds, throughput Y req/sec)
- Include cleanup steps to maintain test environment integrity
- For negative tests: specify EXACT invalid input and EXPECTED error code
- For boundary tests: specify EXACT min/max values (e.g., field length 0, 255, 256 chars)
- For security tests: specify EXACT auth scenarios (missing token, expired token, wrong scope)

**OUTPUT FORMATS REQUIRED:**
1. **Markdown Format** - For human readability (primary output)
2. **JSON Format** - For automation tools (provide at end of response)

Example JSON structure:
```json
[
  {
    "Test_ID": "TC_CBS_SIT_POS_001",
    "Title": "CBS → START Migration - Valid Customer Data - Successful Migration",
    "Category": "Integration",
    "Impacted_Systems": "CBS v2.1, START API v1.0",
    "Integration_Flow": "CBS API → Migration Service → START Database",
    "Priority": "High",
    "Preconditions": ["CBS contains customer CUST_001", "START database empty for CUST_001"],
    "Test_Data": {"customer_id": "CUST_001", "name": "John Doe"},
    "Steps": ["Setup test data", "Execute API call", "Validate response"],
    "Expected_Result": "HTTP 200, customer migrated successfully",
    "Negative": false,
    "Automation_Candidate": true,
    "Traceability": "SCN-001, Release: R1.0"
  }
]
```
"""

# Template for SIT with context and reference doc placeholders
SIT_TEMPLATE_USER_MSG = """You are an AI assistant with expertise in Software Development Life Cycle (SDLC). We are generating comprehensive System Integration Testing (SIT) test cases for migration and integration projects.

Background context and project information is provided below enclosed within 3 ticks.
'''{CONTEXT}'''

{CONTENT_INSTRUCTION}

Create the output in markdown format. Use professional language and tone.

Provide output in BOTH formats:
1. **Markdown Table Format** - For human readability
2. **JSON Format** - For automation tools

{REF_DOC}
"""

SIT_TEMPLATE_REF_DOC = """Use the full normalized Markdown content below as reference to generate the SIT test cases. The document content is enclosed with 3 $ symbols.
$$${SIT_CONTENT}$$$"""

# Build SIT prompt with context and reference document
def build_sit_prompt(context="", sit_content="", mode="standard"):
    """Build SIT prompt with context and reference document"""
    content_instruction = SIT_CONTENT_INSTRUCTION
    
    # Build reference document section
    ref_doc = SIT_TEMPLATE_REF_DOC.format(SIT_CONTENT=sit_content) if sit_content else ""
    
    # Build user message
    user_msg = SIT_TEMPLATE_USER_MSG.format(
        CONTEXT=context,
        CONTENT_INSTRUCTION=content_instruction + "\n\n" + SIT_FORMAT_OUTPUT,
        REF_DOC=ref_doc
    )
    return f"{SIT_SYSTEM_MSG}\n\n{user_msg}"

# Backward compatibility
SIT_STANDARD_PROMPT = f"{SIT_SYSTEM_MSG}\n\n{SIT_CONTENT_INSTRUCTION}\n\n{SIT_FORMAT_OUTPUT}\n\nSIT Document Content to Analyze:"


# Template for SIT with context and reference doc placeholders
SIT_TEMPLATE_USER_MSG = """You are an AI assistant with expertise in System Integration Testing (SIT) for enterprise systems. We are generating comprehensive SIT test cases for integration and migration projects.

Background context and project information is provided below enclosed within 3 ticks.
'''{CONTEXT}'''

{CONTENT_INSTRUCTION}

Create the output in markdown format. Use professional language and tone.

{REF_DOC}
"""

SIT_TEMPLATE_REF_DOC = """Use below document content as reference to generate the SIT test cases. The document content is enclosed with 3 $ symbols.
$$${DOCUMENT_CONTENT}$$$"""

# Build SIT prompt with context and reference document
def build_sit_prompt(context="", document_content="", mode="standard"):
    """Build SIT prompt with context and reference document"""
    if mode == "light":
        content_instruction = SIT_LIGHT_CONTENT_INSTRUCTION
    elif mode == "batch":
        content_instruction = SIT_BATCH_CONTENT_INSTRUCTION
    else:
        content_instruction = SIT_CONTENT_INSTRUCTION
    
    # Build reference document section
    ref_doc = SIT_TEMPLATE_REF_DOC.format(DOCUMENT_CONTENT=document_content) if document_content else ""
    
    # Build user message
    user_msg = SIT_TEMPLATE_USER_MSG.format(
        CONTEXT=context,
        CONTENT_INSTRUCTION=content_instruction + "\n\n" + SIT_FORMAT_OUTPUT,
        REF_DOC=ref_doc
    )
    return f"{SIT_SYSTEM_MSG}\n\n{user_msg}"

# Backward compatibility - keep old format
SIT_STANDARD_PROMPT = f"{SIT_SYSTEM_MSG}\n\n{SIT_CONTENT_INSTRUCTION}\n\n{SIT_FORMAT_OUTPUT}\n\nDocument Content and Context to Analyze:"
SIT_LIGHT_MODE_PROMPT = f"{SIT_SYSTEM_MSG}\n\n{SIT_LIGHT_CONTENT_INSTRUCTION}\n\n{SIT_FORMAT_OUTPUT}\n\nDocument Content and Context to Analyze:"
SIT_BATCH_PROMPT = f"{SIT_SYSTEM_MSG}\n\n{SIT_BATCH_CONTENT_INSTRUCTION}\n\n{SIT_FORMAT_OUTPUT}\n\nIntegration Scenarios to Process:"
