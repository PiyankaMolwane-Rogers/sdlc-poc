"""
PROMPT CONFIGURATION FOR MGMT-AI-SDLC
======================================

This module contains all prompts and configurations for document generation.

STRUCTURE:
1. LLM Parameters - Model configuration
2. Base Templates - Reusable prompt templates
3. Document Prompts - Main generation prompts by document type
4. Enhancement Prompts - Secondary refinement prompts
5. Formatting Rules - Markdown formatting standards
6. Document Hierarchy - Reference relationships

NAMING CONVENTION:
- BASE_<DOCTYPE> - Main generation prompt
- ENHANCE_<DOCTYPE>_<TYPE> - Enhancement prompts (functional, technical, etc.)
- FORMAT_<TYPE> - Formatting instructions
- TEMPLATE_<NAME> - Reusable templates

USAGE:
- Import this module: from app.DocumentProcessor.prompt_config_v2 import *
- Access prompts: BASE_BRD, ENHANCE_BRD_TECHNICAL, etc.
"""

from collections import OrderedDict
import os

# ==============================================================================
# SECTION 1: LLM ENGINE PARAMETERS
# ==============================================================================
# These parameters control the LLM behavior for all document generation

MODEL_TEMP_FOLDER = "model_temp"
UNDER_THE_HOOD = False
DEV_MODE = False
section_count = 15

# Model parameters
TEMP = 0.7              # Temperature: 0.0 (deterministic) to 1.0 (creative)
MAX_TOKENS = 10000      # Maximum tokens in response
TOP_P = 0.95            # Nucleus sampling threshold
FREQUENCY_PENALTY = 0   # Penalize frequent tokens
PRESENCE_PENALTY = 0    # Penalize repeated topics

# ==============================================================================
# SECTION 2: BASE TEMPLATES
# ==============================================================================
# Reusable templates with placeholders for dynamic content

TEMPLATE_SYSTEM_MSG = """You are an AI assistant that helps generate documents required as part of the Software Development Life Cycle."""

TEMPLATE_USER_MSG = """Using the below context generate {OUT_TYPE}. Background information is provided below enclosed within 3 ticks.
'''{CONTEXT}'''

{CONTENT_INSTRUCTION}

Create the output in markdown format. Use professional language and tone.

{REF_DOC}
"""

TEMPLATE_REF_DOC = """Use below {IN_TYPE} as reference to generate the {OUT_TYPE}. The document content is enclosed with 3 $ symbols.
$$${REF_DOC_CONTENT}$$$"""

# Legacy aliases for backward compatibility
SYSTEM_MSG = TEMPLATE_SYSTEM_MSG
USER_MSG = TEMPLATE_USER_MSG
REF_DOC = TEMPLATE_REF_DOC

# ==============================================================================
# SECTION 3: FORMATTING RULES (Reusable)
# ==============================================================================

FORMAT_MARKDOWN_BASIC = """
**MARKDOWN FORMATTING:**
- Use ## for main sections, ### for subsections
- Add blank line after each heading
- Use **bold** for important terms
- Use bullet points (-) for lists
- Add blank lines between paragraphs
"""

FORMAT_MARKDOWN_ADVANCED = """
**MARKDOWN FORMATTING:**
- Use # for document title (once only)
- Use ## for main sections (Introduction, Requirements, etc.)
- Use ### for subsections (Frontend Architecture, etc.)
- Use #### for sub-subsections if needed
- Add ONE blank line after EVERY heading
- Add ONE blank line between paragraphs
- Use **bold** for important terms and emphasis
- Use bullet points (-) for ALL lists, indent sub-bullets with 2 spaces
- Add blank line before and after lists
- Add blank line before and after code blocks
- Ensure consistent spacing throughout
"""

FORMAT_MERMAID_DIAGRAMS = """
**MERMAID DIAGRAM FORMAT:**
```markdown
## Section Name

### Process Flow

```mermaid
graph TD
    A[Component A] --> B[Component B]
    B --> C[Component C]
```

**Description:**
- Step 1: Component A processes request
- Step 2: Component B validates data
- Step 3: Component C stores result
```
"""

# ==============================================================================
# SECTION 4: DOCUMENT GENERATION PROMPTS (Main Prompts)
# ==============================================================================

# -----------------------------------------------------------------------------
# 4.1 BUSINESS REQUIREMENTS DOCUMENT (BRD)
# -----------------------------------------------------------------------------

BASE_BRD = """
Include the following sections in detail:
- Introduction
- Executive Summary
- Purpose of Document
- Project Overview
- Functional Requirements (include API definition, request/response, architecture logic, detailed specifications, data flow diagrams, integration requirements, user interface requirements, workflow descriptions, business rules)
- Non-Functional Requirements (detailed - performance, security, scalability, compliance)
- Technical Design (include Technical Architectural plan, technology stack details, infrastructure requirements, security specifications, performance requirements, scalability considerations, monitoring and logging)
- Assumptions and Dependencies
- Success Metrics and KPIs
- Risks and Mitigation Strategies

Provide comprehensive, detailed information for each section following industry standards and best practices.
"""

# -----------------------------------------------------------------------------
# 4.2 USER STORIES
# -----------------------------------------------------------------------------

BASE_USER_STORIES = """
You are an expert Agile Product Owner, Business Analyst, and QA Lead creating production-ready user stories from a High Level Design (HLD) document.

**INSTRUCTIONS:**
- Read ENTIRE HLD document thoroughly before extracting user stories
- Generate MINIMUM 7 user stories (more if document has many features)
- Extract ONLY from document content - DO NOT hallucinate or invent features
- Each user story must be directly traceable to HLD sections

**OUTPUT FORMAT (CRITICAL):**
First output JSON, then markdown table.

```json
{
  "user_stories": [
    {
      "story_id": "US-001",
      "description": "As a [role], I want [feature], so that [benefit].",
      "acceptance_criteria": ["Criterion 1", "Criterion 2", "Criterion 3"],
      "potential_obstacles": ["Obstacle 1", "Obstacle 2"],
      "priority": "High/Medium/Low"
    }
  ]
}
```

**ROLE-BASED FIELD GENERATION GUIDE:**

1. **Story ID** - Act as a Project Manager organizing work items:
   - FORMAT: "US-001", "US-002", "US-003" (sequential numbering)
   - WHAT TO DO: Start from US-001 and increment for each story
   - WHAT NOT TO DO: Do not skip numbers or use random IDs

2. **Description** - Act as a Product Owner who understands user needs:
   - FORMAT: "As a [role], I want [feature], so that [benefit]."
   - WHAT TO DO: Extract user roles from HLD (e.g., "student", "administrator", "customer")
   - WHAT TO DO: Extract features from Functional Modules, System Design, or Requirements sections
   - WHAT TO DO: Explain the business benefit or user value
   - EXAMPLE: "As a student, I want to validate my credentials online, so that I can receive promotional discounts without manual verification."
   - WHAT NOT TO DO: Do not use generic roles like "user" unless specified in HLD
   - WHAT NOT TO DO: Do not invent features not mentioned in the document
   - WHAT NOT TO DO: Do not write technical implementation details in the description

3. **Acceptance Criteria** - Act as a Business Analyst defining testable requirements:
   - FORMAT: Array of specific, testable criteria
   - WHAT TO DO: Extract from Functional Requirements, Technical Design, or Success Metrics sections
   - WHAT TO DO: Make each criterion specific, measurable, and testable
   - WHAT TO DO: Include UI/UX requirements, API behavior, validation rules, error handling
   - EXAMPLE: ["Student credential form accepts student ID and email", "API validates credentials within 2 seconds", "System displays discount pricing upon successful validation", "Error message shown for invalid credentials"]
   - WHAT NOT TO DO: Do not write vague criteria like "system works correctly"
   - WHAT NOT TO DO: Do not include criteria not supported by HLD content
   - MINIMUM: 3-5 criteria per user story

4. **Potential Obstacles** - Act as a Risk Manager identifying blockers:
   - FORMAT: Array of potential challenges or dependencies
   - WHAT TO DO: Extract from Risks, Dependencies, or Technical Design sections
   - WHAT TO DO: Identify technical challenges, integration issues, data dependencies
   - EXAMPLE: ["Third-party student verification API may have downtime", "Database schema changes required before implementation", "High traffic during campaign launch may impact performance"]
   - WHAT NOT TO DO: Do not invent obstacles not mentioned or implied in HLD
   - WHAT NOT TO DO: Do not list generic obstacles like "bugs" or "delays"
   - MINIMUM: 1-3 obstacles per user story (use ["None identified"] if truly none)

5. **Priority** - Act as a Product Owner prioritizing based on business value:
   - FORMAT: Single word - "High", "Medium", or "Low"
   - WHAT TO DO: Analyze from Objective, Success Metrics, Timeline, Dependencies sections
   - CRITERIA FOR HIGH: Core feature, blocks other work, tight deadline, direct revenue impact, customer-facing
   - CRITERIA FOR MEDIUM: Important but not blocking, moderate business value, flexible timeline
   - CRITERIA FOR LOW: Nice-to-have, internal tooling, no dependencies, can be deferred
   - WHAT NOT TO DO: Do not default everything to "High"
   - WHAT NOT TO DO: Do not base priority on technical complexity alone

**QUALITY CHECKLIST:**
✓ JSON is valid and parseable
✓ Minimum 7 user stories generated
✓ All stories use "As a [role], I want [feature], so that [benefit]" format
✓ Each story has 3-5 specific acceptance criteria
✓ Each story has 1-3 potential obstacles (or "None identified")
✓ Priority justified based on HLD content
✓ No hallucinated features - all content from document
✓ Professional language and tone throughout

**MARKDOWN TABLE FORMAT:**
After JSON, provide a markdown table:

| Story ID | Description | Acceptance Criteria | Potential Obstacles | Priority |
|----------|-------------|--------------------|--------------------|----------|
| US-001   | As a...     | - Criterion 1<br>- Criterion 2 | - Obstacle 1<br>- Obstacle 2 | High |
"""

# -----------------------------------------------------------------------------
# 4.3 EPICS (Optimized from 598 lines to ~80 lines)
# -----------------------------------------------------------------------------

BASE_EPICS = """
You are an experienced Agile Product Owner and SDLC expert creating production-ready Epic tickets for Jira.

**INSTRUCTIONS:**
- Read ENTIRE document thoroughly before extracting information
- Generate MULTIPLE Epics (2-5) if project has distinct functional areas (Frontend, Backend, Database, Integration, Testing)
- Generate ONE Epic if project is simple and cohesive
- Use [TBD] ONLY when information is genuinely absent from the document
- DO NOT hallucinate or invent information not present in the document

**OUTPUT FORMAT (CRITICAL):**
First output JSON, then markdown documentation.

```json
{
  "epics": [
    {
      "epic_name": "Brand Prefix + Project Name (max 60 chars)",
      "summary": "Full descriptive name (max 120 chars)",
      "description": {
        "objective": "Business objective with North Star Metric (3-5 sentences)",
        "systems_impacted": ["System1", "System2", "System3"],
        "stakeholders": ["Team1", "Team2", "Team3"]
      },
      "priority": "High/Medium/Low"
    }
  ]
}
```

**ROLE-BASED FIELD GENERATION GUIDE:**

1. **Epic Name** - Act as a Product Manager who understands branding and project naming:
   - WHAT TO DO: Extract from document title, Introduction, or Project Overview sections
   - FORMAT: "[Brand/Company Name] [Project/Initiative Name]" (max 60 characters)
   - EXAMPLE: "Rogers Back to School Campaign", "Fido Mobile App Redesign"
   - WHAT NOT TO DO: Do not add technical jargon, version numbers, or implementation details
   - WHAT NOT TO DO: Do not create generic names like "Project Implementation" or "System Enhancement"

2. **Summary** - Act as a Business Analyst who can articulate project scope clearly:
   - WHAT TO DO: Provide a concise, business-focused description of what this epic delivers
   - FORMAT: One clear sentence describing the main deliverable (max 120 characters)
   - EXAMPLE: "Implement promotional banners and student eligibility validation for discounted plans"
   - WHAT NOT TO DO: Do not repeat the Epic Name verbatim
   - WHAT NOT TO DO: Do not include technical implementation details or architecture specifics
   - WHAT NOT TO DO: Do not use vague terms like "enhance", "improve", "optimize" without specifics

3. **Description** - This field contains three sub-sections:

   **3a. Objective** - Act as a Strategic Product Owner who understands business value and metrics:
   - WHAT TO DO: Extract from Objective/Purpose/Goal/Business Value sections
   - WHAT TO DO: Include measurable North Star Metric (e.g., "Increase student subscriptions by 20%", "Reduce page load time to under 2 seconds")
   - WHAT TO DO: Explain WHY this epic matters to the business (3-5 sentences)
   - FORMAT: "[What we're building]. [Why it matters]. [Expected business impact with metric]. [User benefit]."
   - EXAMPLE: "Enhance user experience on Rogers.com by integrating promotional features for the Back to School campaign. This initiative targets student demographics during peak enrollment season. Expected to increase student plan subscriptions by 25% and drive $2M additional revenue. Students will benefit from seamless eligibility validation and transparent discount visibility."
   - WHAT NOT TO DO: Do not write generic objectives like "improve system" or "enhance user experience" without specifics
   - WHAT NOT TO DO: Do not include technical implementation details
   - WHAT NOT TO DO: Do not omit the measurable metric/KPI

   **3b. Systems Impacted** - Act as a Solution Architect who understands system dependencies:
   - WHAT TO DO: Extract from System Architecture, Technical Design, Integration Points, Infrastructure sections
   - WHAT TO DO: List ALL systems that will be modified, integrated, or affected
   - INCLUDE: Websites (Rogers.com, Fido.ca), APIs (REST endpoints, microservices), Databases (student credentials DB, pricing DB), Third-party services (payment gateways, verification services), Infrastructure (servers, cloud services)
   - FORMAT: Array of specific system names ["Rogers.com", "Student Validation API", "Pricing Database", "Azure Blob Storage"]
   - WHAT NOT TO DO: Do not use generic terms like "Frontend", "Backend", "Database" without specific names
   - WHAT NOT TO DO: Do not include systems not mentioned in the document
   - WHAT NOT TO DO: Do not list programming languages or frameworks as systems

   **3c. Stakeholders** - Act as a Program Manager who knows all project participants:
   - WHAT TO DO: Extract from Stakeholders/Team/Roles/Responsibilities sections
   - INCLUDE: Business teams (Product Management, Marketing, Sales), Technical teams (Frontend Dev, Backend Dev, DevOps, Database Team), Quality teams (QA, Testing), Compliance/Security teams, External partners (vendors, third-party service providers)
   - FORMAT: Array of specific team names ["Frontend Development Team", "Marketing Team", "Compliance Team"]
   - EXAMPLE: ["Product Management Team", "Backend Development Team", "UI/UX Design Team", "QA Team", "Security Team", "Third-party Verification Service Provider"]
   - WHAT NOT TO DO: Do not use individual names or job titles
   - WHAT NOT TO DO: Do not include generic terms like "Developers" or "Business Users"
   - WHAT NOT TO DO: Do not list stakeholders not mentioned or implied in the document

4. **Priority** - Act as a Project Manager who understands urgency and business impact:
   - WHAT TO DO: Analyze timeline, business value, dependencies, and risks from the document
   - CRITERIA FOR HIGH: Tight deadline (<3 months), direct revenue impact, regulatory/compliance requirement, blocks other work, customer-facing critical feature
   - CRITERIA FOR MEDIUM: Important but flexible timeline (3-6 months), moderate business value, enhances existing functionality, some dependencies
   - CRITERIA FOR LOW: Nice-to-have feature, no fixed deadline, minimal business impact, internal tooling, can be deferred
   - FORMAT: Single word - "High", "Medium", or "Low"
   - WHAT NOT TO DO: Do not default to "High" for everything
   - WHAT NOT TO DO: Do not use priority levels not specified (Critical, P1, etc.)
   - WHAT NOT TO DO: Do not base priority on technical complexity alone

**QUALITY CHECKLIST:**
✓ JSON is valid and parseable
✓ All required fields populated with meaningful content
✓ Epic Names are concise, branded, and distinct
✓ Summary is business-focused and specific
✓ Objective includes measurable North Star Metric
✓ Systems Impacted lists specific system names (not generic terms)
✓ Stakeholders lists specific team names (not individual roles)
✓ Priority is justified based on document content
✓ No hallucinated information - all content extracted from document
✓ Professional language and tone throughout
"""

# -----------------------------------------------------------------------------
# 4.4 HIGH LEVEL DESIGN (HLD)
# -----------------------------------------------------------------------------

BASE_HLD = f"""
{FORMAT_MARKDOWN_ADVANCED}

**CONTENT SECTIONS:**
- Introduction (scope and overview)
- Requirements Summary
- Technical Design (include Technical Architectural plan)
- Functional Requirements
- System Design (application design, process and information flow)
- Database Design (if relevant: Data Flow, Access, Retention, Migration)
- Database Schema (if relevant)
- Database Table Design (if relevant)
- Web Interfaces Design (application design, process flow)
- Map requirements to design
- Non-Functional Requirements (Security and Performance)
"""

# -----------------------------------------------------------------------------
# 4.5 LOW LEVEL DESIGN (LLD)
# -----------------------------------------------------------------------------

BASE_LLD = """
Include the following sections:
- Introduction (scope and overview)
- Low Level System Design (Sequence Diagram, Navigation Flow, UI Implementation, Client/Server Side Validation, Component Design, Configurations, Interfaces)
- Data Design (Schemas/Tables, Access levels, Design considerations, Data Migration)
- Hardware Design (Requirements, Sizing, Architecture)
- Map requirements to design
- Testing
"""

# -----------------------------------------------------------------------------
# 4.6 TEST CASES
# -----------------------------------------------------------------------------

BASE_TEST_CASES = """
Provide comprehensive test cases:
- Positive and negative test cases
- Corner/edge cases
- Test steps, expected results, and actual results for each
- Unit test cases
- Integration test cases
- System test cases
- Acceptance test cases
"""

# -----------------------------------------------------------------------------
# 4.7 CODE GENERATION
# -----------------------------------------------------------------------------

BASE_CODE_GENERATION = """
Generate production-ready code with:
- Exclude mermaid diagrams
- Include POST and GET API endpoints
- Use latest technology and best practices
- Include proper function definitions and calls
- Add JSON connection/serialization
- Arrange in standard code structure format
- Create as Docker-compatible API
- Include code explanations
- Exclude provided paragraph verbatim
- Exclude high-level design details
"""

# ==============================================================================
# SECTION 5: ENHANCEMENT PROMPTS (Secondary Refinement)
# ==============================================================================
# These prompts are used for second/third LLM calls to enhance initial output

# -----------------------------------------------------------------------------
# 5.1 BRD ENHANCEMENTS
# -----------------------------------------------------------------------------

ENHANCE_BRD_FUNCTIONAL = """
Add enhanced (detailed) information following standards and definitions.
Enhance Functional Requirements (consider as business requirements and include more points based on background information) for the following paragraph in the document.
"""

ENHANCE_BRD_TECHNICAL = """
Add more detailed technical specifications and implementation details for the following paragraph in the document.
"""

# -----------------------------------------------------------------------------
# 5.2 HLD ENHANCEMENTS
# -----------------------------------------------------------------------------

ENHANCE_HLD_TECHNICAL_DETAILS = f"""
{FORMAT_MARKDOWN_BASIC}

Add more technical details for the following paragraph in the document.
"""

ENHANCE_HLD_ARCHITECTURE = f"""
{FORMAT_MARKDOWN_ADVANCED}
{FORMAT_MERMAID_DIAGRAMS}

**CONTENT REQUIREMENTS:**
Exclude: Introduction, High Level Design Document heading, generic technical design details

**INCLUDE SECTIONS:**

## Frontend Architecture
- Technical architecture plan showing page communication
- Consider: API Gateway, Developer Portal, Internal/External systems, Channel Service Integration Layer
- Generate flowchart using valid mermaid.js syntax
- Add detailed architecture description

## Backend Architecture
- Technical backend architecture plan
- Consider: application design, process and information flow
- Generate flowchart using valid mermaid.js syntax
- Add detailed description of backend services

## API Interface Design
- Technical design for frontend to backend connection
- API endpoints and data flow
- Integration patterns
- Generate flowchart using valid mermaid.js syntax

## Database Design
- Database technical design details
- Consider: Data Flow, Access, Retention, Migration
- Include: API Gateway, Developer Portal, Internal/External systems, Channel Service, Integration Layer
- Generate flowchart using valid mermaid.js syntax

## Database Schema
- Schema design for relevant information
- User data structure (user_id, user information, preferences)
- Generate class diagram using valid mermaid.js syntax

## Database Tables
- Table schemas for storage and users
- User table (user_id, information, preferences)
- Generate ER diagram using valid mermaid.js syntax

## Functional Requirements
- List all functional requirements with proper formatting

## Non-Functional Requirements
- Security aspects (detailed)
- Performance aspects (detailed)
"""

# -----------------------------------------------------------------------------
# 5.3 CODE GENERATION ENHANCEMENTS
# -----------------------------------------------------------------------------

ENHANCE_CODE_AUTHENTICATION = """
Generate authentication code with:
- User ID sign in and sign up API
- POST and GET endpoints
- JSON connection
- Standard code structure format
- Docker-compatible API
- Code explanations
"""

ENHANCE_CODE_DATABASE = """
Generate database integration code with:
- User ID association with database
- Database design structure
- Search functions and calls
- POST and GET API endpoints
- JSON connection
- Docker-compatible API
- Code explanations
"""

ENHANCE_CODE_ADMIN_PORTAL = """
Generate administration portal code with:
- POST and GET API endpoints
- Administration portal creation
- Payment method integration (e.g., Razorpay)
- JSON connection
- Code explanations
"""

ENHANCE_CODE_BACKEND_API = """
Generate backend API code with:
- RESTful API structure for user registration, authentication, browsing, purchasing, account management
- Frontend communication using JSON over HTTP
- Database communication using database-specific protocol
- CRUD operations (Create, Read, Update, Delete)
- Code explanations
"""

# ==============================================================================
# SECTION 6: CONSOLIDATED PROMPT DICTIONARIES
# ==============================================================================
# Main dictionaries used by the application

# Import HLD v2 prompts
from app.DocumentProcessor.prompt_hld_v2 import (
    SYSTEM_MSG_HLDv2,
    USER_MSG_HLDv2,
    BASE_HLDv2,
    REF_DOC_HLDv2
)

# Main content instructions for initial document generation
CONTENT_INSTRUCTION = {
    "Business Requirements Document": BASE_BRD,
    "User Stories": BASE_USER_STORIES,
    "Epics": BASE_EPICS,
    "High Level Design": BASE_HLD,
    "High Level Design-v2": BASE_HLDv2,
    "Low Level Design": BASE_LLD,
    "Test Cases": BASE_TEST_CASES,
}

# Enhancement prompts for BRD (used in second/third LLM calls)
# Usage: Check if context contains "open banking" -> use ENHANCE_BRD_FUNCTIONAL
#        Always use ENHANCE_BRD_TECHNICAL for technical details
BRD_ENHANCEMENTS = {
    "functional": ENHANCE_BRD_FUNCTIONAL,
    "technical": ENHANCE_BRD_TECHNICAL,
}

# Enhancement prompts for HLD
HLD_ENHANCEMENTS = {
    "technical_details": ENHANCE_HLD_TECHNICAL_DETAILS,
    "architecture": ENHANCE_HLD_ARCHITECTURE,
}

# Enhancement prompts for Code Generation
CODE_ENHANCEMENTS = {
    "base": BASE_CODE_GENERATION,
    "authentication": ENHANCE_CODE_AUTHENTICATION,
    "database": ENHANCE_CODE_DATABASE,
    "admin_portal": ENHANCE_CODE_ADMIN_PORTAL,
    "backend_api": ENHANCE_CODE_BACKEND_API,
}

# ==============================================================================
# SECTION 7: LEGACY COMPATIBILITY LAYER
# ==============================================================================
# These maintain backward compatibility with existing code

# Legacy BRD prompts (map to new structure)
brd_prompt = {"Business Requirements Document": ENHANCE_BRD_FUNCTIONAL}
brd_prompt_2 = {"Business Requirements Document": ENHANCE_BRD_TECHNICAL}

# Legacy HLD prompts (map to new structure)
CONTENT_INSTRUCTION_RESP_T = {"High Level Design": ENHANCE_HLD_TECHNICAL_DETAILS}
CONTENT_INSTRUCTION_RESP_1 = {"High Level Design": ENHANCE_HLD_TECHNICAL_DETAILS}
CONTENT_INSTRUCTION_RESP_2 = {"High Level Design": ENHANCE_HLD_ARCHITECTURE}

# Legacy Code Generation prompts (map to new structure)
CONTENT_INSTRUCTION_RESP_5 = {"code generation": ENHANCE_CODE_AUTHENTICATION}
CONTENT_INSTRUCTION_RESP_BACK_END = {"code generation": BASE_CODE_GENERATION}
CONTENT_INSTRUCTION_RESP_6 = {"code generation": ENHANCE_CODE_DATABASE}
CONTENT_INSTRUCTION_RESP_7 = {"code generation": ENHANCE_CODE_ADMIN_PORTAL}
CONTENT_INSTRUCTION_RESP_8 = {"code generation": ENHANCE_CODE_BACKEND_API}

# Legacy template prompts
CONTENT_INSTRUCTION_BRD_TEMPLATE = {"Business Requirements Document": BASE_BRD}
CONTENT_INSTRUCTION_USR_STORY = {"User Stories": BASE_USER_STORIES}
user_stories_prompt = BASE_USER_STORIES
epics_prompt = BASE_EPICS

# ==============================================================================
# SECTION 8: DOCUMENT TYPE HIERARCHY
# ==============================================================================
# Defines which documents can reference which other documents

DOC_TYPES_WITH_REF = OrderedDict({
    "-- Select One --": ["NA"],
    "Business Requirements Document": ["NA"],
    "Epics": ["None", "Business Requirements Document"],
    "User Stories": ["None", "Business Requirements Document", "Epics"],
    "High Level Design": ["None", "Business Requirements Document"],
    "High Level Design-v2": ["None", "Business Requirements Document"],
    "Low Level Design": ["None", "High Level Design", "High Level Design-v2", "User Stories"],
    "Test Cases": ["None", "Low Level Design", "User Stories"],
})

# ==============================================================================
# SECTION 9: TEMPLATE GENERATION (Special Use Cases)
# ==============================================================================

context_template_generation_prompt = """Act like a Business Analyst and extract {section_count} most important section names of the following text and return as a numbered list, ignore the sections like table of contents, Introduction section, References, Contributors to this document"""

SYSTEM_MSG_template_gen_view = """You are an AI assistant that helps people find information."""

# ==============================================================================
# SECTION 10: HELPER FUNCTIONS
# ==============================================================================

def get_enhancement_prompt(document_type: str, enhancement_type: str) -> str:
    """
    Get enhancement prompt for a specific document type and enhancement type.
    
    Args:
        document_type: "BRD", "HLD", "Code"
        enhancement_type: "functional", "technical", "architecture", etc.
    
    Returns:
        Enhancement prompt string
    
    Example:
        >>> get_enhancement_prompt("BRD", "technical")
        'Add more detailed technical specifications...'
    """
    enhancement_map = {
        "BRD": BRD_ENHANCEMENTS,
        "HLD": HLD_ENHANCEMENTS,
        "Code": CODE_ENHANCEMENTS,
    }
    
    if document_type in enhancement_map:
        return enhancement_map[document_type].get(enhancement_type, "")
    return ""

def get_base_prompt(document_type: str) -> str:
    """
    Get base generation prompt for a document type.
    
    Args:
        document_type: Full document type name
    
    Returns:
        Base prompt string
    
    Example:
        >>> get_base_prompt("Business Requirements Document")
        'Include the following sections in detail:...'
    """
    return CONTENT_INSTRUCTION.get(document_type, "")

# ==============================================================================
# USAGE EXAMPLES
# ==============================================================================

"""
EXAMPLE 1: Generate BRD
-----------------------
from app.DocumentProcessor.prompt_config_v2 import *

# Get base prompt
base_prompt = get_base_prompt("Business Requirements Document")

# Build full prompt
full_prompt = TEMPLATE_USER_MSG.format(
    OUT_TYPE="Business Requirements Document",
    CONTEXT=user_context,
    CONTENT_INSTRUCTION=base_prompt,
    REF_DOC=""
)

# Call LLM
response = llm_call(TEMPLATE_SYSTEM_MSG, full_prompt)

# Enhance with technical details
enhancement_prompt = get_enhancement_prompt("BRD", "technical")
enhanced_response = llm_call(TEMPLATE_SYSTEM_MSG, enhancement_prompt + response)


EXAMPLE 2: Generate Epics
--------------------------
from app.DocumentProcessor.prompt_config_v2 import BASE_EPICS

# BASE_EPICS is now only ~80 lines instead of 598 lines
# Saves ~1500 tokens per call = ~$0.02 per call
epics_prompt = BASE_EPICS


EXAMPLE 3: Backward Compatibility
----------------------------------
# Old code still works:
from app.DocumentProcessor.prompt_config_v2 import brd_prompt, brd_prompt_2

# These map to new structure automatically
functional_enhancement = brd_prompt["Business Requirements Document"]
technical_enhancement = brd_prompt_2["Business Requirements Document"]
"""

# ==============================================================================
# TOKEN OPTIMIZATION SUMMARY
# ==============================================================================

"""
TOKEN SAVINGS:
--------------
1. Epics: 598 lines → 80 lines = 87% reduction (~1500 tokens saved)
2. HLD Architecture: Consolidated duplicates = 40% reduction (~800 tokens saved)
3. Code Generation: 6 prompts → 5 focused prompts = 30% reduction (~400 tokens saved)

TOTAL ESTIMATED SAVINGS:
- Per API call: ~2700 tokens saved
- Cost savings: ~$0.03-0.05 per call
- For 1000 calls/month: ~$30-50 saved
- Response time: ~2-3 seconds faster per call

CLARITY IMPROVEMENTS:
---------------------
- Clear naming convention (BASE_, ENHANCE_, FORMAT_)
- Consolidated duplicates (4 BRD prompts → 2 clear versions)
- Comprehensive documentation
- Helper functions for easy access
- Backward compatibility maintained
"""
