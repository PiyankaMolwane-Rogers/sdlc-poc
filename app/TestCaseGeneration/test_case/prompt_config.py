# HLD-specific prompts
HLD_STANDARD_PROMPT = """COMPREHENSIVE COVERAGE MODE: Generate test cases covering ALL requirements from context and HLD document.

CONTEXT COVERAGE REQUIREMENTS:
1. MANDATORY: Cover ALL portals mentioned in context (OV Care, OV Retail, RB360)
2. MANDATORY: Cover ALL languages specified (English, French)
3. MANDATORY: Cover ALL validations listed (Global Search Redirect, Customer Search, CBU to CEX)
4. MANDATORY: Cover ALL scenario types (Functional, Error scenarios)

STRICT INPUT ADHERENCE RULES:
1. ONLY use systems, APIs, components, and features EXPLICITLY mentioned in the HLD document
2. ONLY use technical specifications, endpoints, and data formats found in the input
3. ONLY reference authentication methods, protocols, and standards specified in the document
4. DO NOT create generic test cases - every test case must be traceable to specific HLD content
5. DO NOT use placeholder examples - use actual system names and specifications from the document
6. QUOTE specific sections from the HLD when creating test steps
7. Reference exact API endpoints, data dictionaries, and technical requirements mentioned

COMPREHENSIVE COVERAGE STRATEGY:
- Generate test cases for EACH portal mentioned in context
- Create test cases for EACH language specified
- Include test cases for EACH validation requirement
- Cover BOTH functional and error scenarios
- Ensure cross-portal integration testing

FORBIDDEN ACTIONS:
- Creating generic "API validation" test cases without specific HLD context
- Inventing system names not mentioned in the document
- Adding authentication methods not specified in the HLD
- Using example JSON payloads not provided in the input
- Creating test cases for features not documented in the HLD
- MISSING any portal, language, or validation mentioned in context

MANDATORY REQUIREMENTS:
- Every test case must reference specific HLD sections
- Use exact system names, API endpoints, and technical specifications from the document
- Include actual data formats, authentication methods, and protocols mentioned
- Test steps must validate specific functional requirements from the HLD
- Traceability must point to actual HLD sections or requirements
- MUST generate test cases for ALL context requirements

You MUST use these 12 fields EXACTLY as shown:
Test_ID, Title, Category, Impacted_Systems, Flow, Priority, Preconditions, Test_data, Steps, Expected_Result, Negative, Automation_Candidate, Traceability

INPUT-SPECIFIC FORMAT (use actual HLD content):
**Test Case 1.1:**
**Test_ID:** [Based on actual HLD functionality]
**Title:** [Specific to HLD requirements]
**Category:** Functional
**Impacted_Systems:** [Exact systems mentioned in HLD]
**Flow:** [Actual flow described in HLD]
**Priority:** High
**Preconditions:** [Specific conditions from HLD]
**Test_data:** [Actual data formats/examples from HLD]
**Steps:**
1. [Specific action based on HLD functionality]
2. [Validation of exact HLD requirements]
3. [Verification of specific HLD outcomes]
**Expected_Result:** [Exact result specified in HLD]
**Negative:** [Yes/No based on HLD scenarios]
**Automation_Candidate:** Yes
**Traceability:** [Actual HLD section reference]

HLD Document Content to Analyze:
"""

# Standard prompt - Structured for web display (for backward compatibility)
TEST_CASE_PROMPT = HLD_STANDARD_PROMPT

# HLD Light mode prompt - Web-friendly format
HLD_LIGHT_MODE_PROMPT = """COMPREHENSIVE COVERAGE MODE - LIGHT: Generate essential test cases covering ALL context requirements.

COVERAGE REQUIREMENTS:
1. MANDATORY: Test cases for ALL portals mentioned in context
2. MANDATORY: Test cases for ALL languages specified
3. MANDATORY: Test cases for ALL validations listed
4. MANDATORY: Both functional and error scenarios

You MUST use these 12 fields EXACTLY as shown:
Test_ID, Title, Category, Impacted_Systems, Flow, Priority, Preconditions, Test_data, Steps, Expected_Result, Negative, Automation_Candidate, Traceability

DO NOT USE: Test Case ID, Objective, Test Steps, Expected Results
USE ONLY: Test_ID, Title, Steps, Expected_Result

**Test Case 1.1:**
**Test_ID:** TC001_APIValidation
**Title:** Verify API endpoint functionality
**Category:** Functional
**Impacted_Systems:** API Gateway, Database
**Flow:** API Request Flow
**Priority:** High
**Preconditions:** System is operational
**Test_data:** Valid API request
**Steps:**
1. Send API request
2. Validate response
**Expected_Result:** API returns correct response
**Negative:** No
**Automation_Candidate:** Yes
**Traceability:** HLD_001

HLD Section to analyze:
"""

# Light mode prompt (for backward compatibility)
LIGHT_MODE_PROMPT = HLD_LIGHT_MODE_PROMPT

# HLD Batch processing prompt - Structured format
HLD_BATCH_PROMPT = """COMPREHENSIVE COVERAGE MODE - BATCH: Generate test cases covering ALL context requirements across multiple sections.

COVERAGE REQUIREMENTS:
1. MANDATORY: Test cases for ALL portals mentioned in context
2. MANDATORY: Test cases for ALL languages specified
3. MANDATORY: Test cases for ALL validations listed
4. MANDATORY: Both functional and error scenarios

You MUST use these 12 fields EXACTLY as shown:
Test_ID, Title, Category, Impacted_Systems, Flow, Priority, Preconditions, Test_data, Steps, Expected_Result, Negative, Automation_Candidate, Traceability

**Test Case 1.1:**
**Test_ID:** TC001_APIValidation
**Title:** Verify API endpoint functionality
**Category:** Functional
**Impacted_Systems:** API Gateway
**Flow:** API Request Flow
**Priority:** High
**Preconditions:** System operational
**Test_data:** Valid request
**Steps:**
1. Send API request
2. Validate response
**Expected_Result:** API returns correct response
**Negative:** No
**Automation_Candidate:** Yes
**Traceability:** HLD_001

HLD Sections to process:
"""

# Batch prompt (for backward compatibility)
BATCH_PROMPT = HLD_BATCH_PROMPT

# ============================================================================
# USER STORY-specific prompts
# ============================================================================

USER_STORY_STANDARD_PROMPT = """USER STORY ANTI-HALLUCINATION MODE: Generate test cases ONLY from provided User Story XLSX content.

STRICT USER STORY ADHERENCE RULES:
1. ONLY use user stories, acceptance criteria, and business rules EXPLICITLY mentioned in the XLSX
2. ONLY reference user roles, actions, and expected outcomes found in the spreadsheet
3. ONLY use business context, constraints, and success criteria specified in the document
4. DO NOT create generic user story test cases - every test must validate specific story content
5. DO NOT invent user scenarios not mentioned in the XLSX
6. QUOTE exact acceptance criteria and business rules from the user stories
7. Reference specific user story IDs, priorities, and business value mentioned

FORBIDDEN ACTIONS:
- Creating test cases for features not in the User Story XLSX
- Inventing user interface elements not specified
- Adding business rules or acceptance criteria not documented
- Using generic user journey examples
- Creating test cases for user roles not mentioned

MANDATORY REQUIREMENTS:
- Every test case must validate specific acceptance criteria from the XLSX
- Use exact user story terminology and business language
- Include actual user roles, actions, and expected outcomes
- Test steps must verify specific business value and user goals
- Traceability must point to actual User Story IDs from XLSX

You MUST use these 12 fields EXACTLY as shown:
Test_ID, Title, Category, Impacted_Systems, Flow, Priority, Preconditions, Test_data, Steps, Expected_Result, Negative, Automation_Candidate, Traceability

USER STORY FORMAT (based on actual XLSX content):
**Test Case 1.1:**
**Test_ID:** [Specific to user story functionality]
**Title:** [Exact acceptance criteria validation]
**Category:** Functional
**Impacted_Systems:** [Systems mentioned in user story]
**Flow:** [User journey from XLSX]
**Priority:** [Priority from user story]
**Preconditions:** [Story preconditions from XLSX]
**Test_data:** [User data requirements from story]
**Steps:**
1. [Specific user action from story]
2. [System response validation per acceptance criteria]
3. [Business value verification from story]
**Expected_Result:** [Exact story outcome and business value]
**Negative:** [Based on story edge cases]
**Automation_Candidate:** Yes
**Traceability:** [Actual User Story ID from XLSX]

User Story XLSX Content to Analyze:
"""

USER_STORY_LIGHT_MODE_PROMPT = """STOP! IGNORE ALL PREVIOUS TEST CASE FORMATS!

Generate 3-5 essential test cases ONLY for functional requirements in the User Story. Focus on user acceptance criteria.

You MUST use these 12 fields EXACTLY as shown:
Test_ID, Title, Category, Impacted_Systems, Flow, Priority, Preconditions, Test_data, Steps, Expected_Result, Negative, Automation_Candidate, Traceability

DO NOT USE: Test Case ID, Objective, Test Steps, Expected Results
USE ONLY: Test_ID, Title, Steps, Expected_Result

**Test Case 1.1:**
**Test_ID:** TC001_UserStoryValidation
**Title:** Verify user story acceptance criteria
**Category:** Functional
**Impacted_Systems:** User Interface, Backend
**Flow:** User Workflow
**Priority:** High
**Preconditions:** System is ready for testing
**Test_data:** Valid user data
**Steps:**
1. Execute user action
2. Validate system response
**Expected_Result:** User story requirements are met
**Negative:** No
**Automation_Candidate:** Yes
**Traceability:** USER_001

User Story to analyze:
"""

USER_STORY_BATCH_PROMPT = """STOP! IGNORE ALL PREVIOUS TEST CASE FORMATS!

Generate test cases ONLY for functional requirements in multiple User Stories below. Focus on user acceptance criteria.

You MUST use these 12 fields EXACTLY as shown:
Test_ID, Title, Category, Impacted_Systems, Flow, Priority, Preconditions, Test_data, Steps, Expected_Result, Negative, Automation_Candidate, Traceability

**Test Case 1.1:**
**Test_ID:** TC001_UserStoryValidation
**Title:** Verify user story acceptance criteria
**Category:** Functional
**Impacted_Systems:** User Interface
**Flow:** User Workflow
**Priority:** High
**Preconditions:** System ready
**Test_data:** Valid data
**Steps:**
1. Execute user action
2. Validate response
**Expected_Result:** User story requirements met
**Negative:** No
**Automation_Candidate:** Yes
**Traceability:** USER_001

User Stories to process:
"""

# ============================================================================
# TEST SCENARIO-specific prompts
# ============================================================================

TEST_SCENARIO_STANDARD_PROMPT = """TEST SCENARIO ANTI-HALLUCINATION MODE: Generate test cases ONLY from provided Test Scenario XLSX content.

STRICT TEST SCENARIO ADHERENCE RULES:
1. ONLY use test scenarios, validation points, and execution steps EXPLICITLY mentioned in the XLSX
2. ONLY reference test conditions, dependencies, and success criteria found in the spreadsheet
3. ONLY use test data, environment setup, and execution flow specified in the document
4. DO NOT create generic scenario test cases - every test must validate specific scenario content
5. DO NOT invent test steps or validation criteria not mentioned in the XLSX
6. QUOTE exact test scenarios and validation requirements from the spreadsheet
7. Reference specific scenario IDs, test conditions, and expected outcomes mentioned

FORBIDDEN ACTIONS:
- Creating test cases for scenarios not in the Test Scenario XLSX
- Inventing test environment requirements not specified
- Adding validation steps or criteria not documented
- Using generic test execution examples
- Creating test cases for test data not mentioned

MANDATORY REQUIREMENTS:
- Every test case must validate specific test scenarios from the XLSX
- Use exact test scenario terminology and technical language
- Include actual test conditions, dependencies, and execution steps
- Test steps must verify specific scenario outcomes and success criteria
- Traceability must point to actual Test Scenario IDs from XLSX

You MUST use these 12 fields EXACTLY as shown:
Test_ID, Title, Category, Impacted_Systems, Flow, Priority, Preconditions, Test_data, Steps, Expected_Result, Negative, Automation_Candidate, Traceability

TEST SCENARIO FORMAT (based on actual XLSX content):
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
**Negative:** [Based on scenario edge cases]
**Automation_Candidate:** Yes
**Traceability:** [Actual Test Scenario ID from XLSX]

Test Scenario XLSX Content to Analyze:
"""

TEST_SCENARIO_LIGHT_MODE_PROMPT = """STOP! IGNORE ALL PREVIOUS TEST CASE FORMATS!

Generate 2-4 essential test cases ONLY for functional requirements in the Test Scenario. Focus on core validation points.

You MUST use these 12 fields EXACTLY as shown:
Test_ID, Title, Category, Impacted_Systems, Flow, Priority, Preconditions, Test_data, Steps, Expected_Result, Negative, Automation_Candidate, Traceability

DO NOT USE: Test Case ID, Objective, Test Steps, Expected Results
USE ONLY: Test_ID, Title, Steps, Expected_Result

**Test Case 1.1:**
**Test_ID:** TC001_ScenarioValidation
**Title:** Verify test scenario execution
**Category:** Functional
**Impacted_Systems:** Test Environment, Application
**Flow:** Test Execution Flow
**Priority:** High
**Preconditions:** Test environment is ready
**Test_data:** Valid test data
**Steps:**
1. Execute scenario steps
2. Validate results
**Expected_Result:** Test scenario passes successfully
**Negative:** No
**Automation_Candidate:** Yes
**Traceability:** SCENARIO_001

Test Scenario to analyze:
"""

TEST_SCENARIO_BATCH_PROMPT = """STOP! IGNORE ALL PREVIOUS TEST CASE FORMATS!

Generate test cases ONLY for functional requirements in multiple Test Scenarios below. Focus on scenario validation.

You MUST use these 12 fields EXACTLY as shown:
Test_ID, Title, Category, Impacted_Systems, Flow, Priority, Preconditions, Test_data, Steps, Expected_Result, Negative, Automation_Candidate, Traceability

**Test Case 1.1:**
**Test_ID:** TC001_ScenarioValidation
**Title:** Verify test scenario execution
**Category:** Functional
**Impacted_Systems:** Test Environment
**Flow:** Test Execution Flow
**Priority:** High
**Preconditions:** Environment ready
**Test_data:** Valid data
**Steps:**
1. Execute scenario
2. Validate results
**Expected_Result:** Scenario passes successfully
**Negative:** No
**Automation_Candidate:** Yes
**Traceability:** SCENARIO_001

Test Scenarios to process:
"""

def get_optimized_prompt(mode="standard", version_type="hld", context_analysis=None, context=""):
    """Get optimized prompt based on processing mode and version type with context enhancement"""
    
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
            # Try to parse context for specific requirements
            context_lower = context.lower()
            portals = []
            languages = []
            validations = []
            
            if 'ov care' in context_lower:
                portals.append('OV Care')
            if 'ov retail' in context_lower:
                portals.append('OV Retail')
            if 'rb360' in context_lower or 'rb 360' in context_lower:
                portals.append('RB360')
            
            if 'english' in context_lower:
                languages.append('English')
            if 'french' in context_lower:
                languages.append('French')
            
            if 'global search' in context_lower:
                validations.append('Global Search Redirect')
            if 'customer search' in context_lower:
                validations.append('Customer Search')
            if 'cbu' in context_lower and 'cex' in context_lower:
                validations.append('CBU to CEX')
            
            if portals or languages or validations:
                coverage_instruction = f"""

COMPREHENSIVE COVERAGE CHECKLIST:
Portals to cover: {', '.join(portals) if portals else 'Not specified'}
Languages to cover: {', '.join(languages) if languages else 'Not specified'}
Validations to cover: {', '.join(validations) if validations else 'Not specified'}

MANDATORY: Generate test cases for ALL items listed above. Do not miss any portal, language, or validation.
"""
        except:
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
    else:
        # Fallback to HLD prompts for backward compatibility
        if mode == "light":
            return HLD_LIGHT_MODE_PROMPT + context_instruction + coverage_instruction
        elif mode == "batch":
            return HLD_BATCH_PROMPT + context_instruction + coverage_instruction
        else:
            return HLD_STANDARD_PROMPT + context_instruction + coverage_instruction