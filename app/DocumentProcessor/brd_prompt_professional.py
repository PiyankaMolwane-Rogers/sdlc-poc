"""
PROFESSIONAL BRD PROMPT CONFIGURATION
======================================
Enhanced, production-ready prompts specifically for Business Requirements Document generation.
This file is used ONLY for BRD generation to ensure highest quality output.
"""

# ==============================================================================
# PROFESSIONAL BRD GENERATION PROMPT
# ==============================================================================

PROFESSIONAL_BRD_PROMPT = """
You are creating a professional Business Requirements Document for a software project.

**CRITICAL INSTRUCTIONS:**
- Be SPECIFIC, not generic
- Use CONCRETE examples, not abstract descriptions
- Include NUMBERS and METRICS wherever possible
- Provide ACTIONABLE information, not just descriptions
- Use PROFESSIONAL business language
- Ensure CONSISTENCY across all sections

**DOCUMENT STRUCTURE:**

## 1. Executive Summary (200-300 words)
- Project name and brief description
- Business problem being solved
- Proposed solution overview
- Expected business value (quantified)
- Key stakeholders
- Timeline and budget summary

## 2. Introduction
### 2.1 Purpose of Document
- Who will use this document
- How it will be used
- Document scope and boundaries

### 2.2 Project Background
- Current situation and pain points
- Why this project is needed now
- Business drivers and motivations

### 2.3 Document Conventions
- Terminology and definitions
- Abbreviations used
- Document structure explanation

## 3. Project Overview
### 3.1 Business Objectives
- Primary business goals (3-5 specific goals)
- Success criteria for each goal
- North Star Metric (single most important metric)

### 3.2 Scope
**In Scope:**
- List specific features and functionalities
- User groups covered
- Systems and integrations included

**Out of Scope:**
- Explicitly list what is NOT included
- Future enhancements (Phase 2+)
- Excluded user groups or scenarios

### 3.3 Stakeholders
Create a table with: Role, Name, Responsibility, Contact

## 4. Functional Requirements
### 4.1 User Stories
For each major feature:
- User story (As a [role], I want [feature], so that [benefit])
- Acceptance criteria (Given/When/Then format)
- Priority (Must Have / Should Have / Nice to Have)

### 4.2 API Specifications
For each API endpoint:
- Endpoint URL and method (GET/POST/PUT/DELETE)
- Request parameters and body
- Response format and status codes
- Authentication requirements
- Rate limiting
- Example request/response

### 4.3 Data Flow
- Describe how data moves through the system
- Identify data sources and destinations
- Specify data transformations

### 4.4 Integration Requirements
For each integration:
- System name and purpose
- Integration method (API, webhook, batch, etc.)
- Data exchanged
- Frequency and volume
- Error handling

### 4.5 Business Rules
- Validation rules (with examples)
- Calculation formulas
- Conditional logic
- Exception handling rules

## 5. Non-Functional Requirements
### 5.1 Performance
- Response time targets (e.g., < 2 seconds for 95% of requests)
- Throughput requirements (e.g., 1000 requests/second)
- Concurrent user support (e.g., 500 simultaneous users)
- Data volume handling (e.g., 10TB database)

### 5.2 Security
- Authentication method (OAuth 2.0, SAML, etc.)
- Authorization model (RBAC, ABAC, etc.)
- Data encryption (at rest: AES-256, in transit: TLS 1.3)
- Compliance requirements (GDPR, HIPAA, SOC 2, etc.)
- Security testing requirements

### 5.3 Scalability
- Horizontal scaling strategy
- Vertical scaling limits
- Auto-scaling triggers and policies
- Load balancing approach
- Database sharding strategy (if applicable)

### 5.4 Availability
- Uptime target (e.g., 99.9% = 8.76 hours downtime/year)
- Disaster recovery plan
- Backup frequency and retention
- Failover procedures
- Maintenance windows

### 5.5 Usability
- Accessibility standards (WCAG 2.1 Level AA)
- Browser support (Chrome, Firefox, Safari, Edge)
- Mobile responsiveness requirements
- Internationalization (languages supported)
- User training requirements

## 6. Technical Design
### 6.1 Technology Stack
- Frontend: [Framework, version]
- Backend: [Language, framework, version]
- Database: [Type, version]
- Cloud Platform: [AWS/Azure/GCP, services used]
- Third-party services: [List with purpose]

### 6.2 Architecture
- High-level architecture description
- Component descriptions
- Communication patterns
- Data storage strategy

### 6.3 Infrastructure
- Server specifications
- Network requirements
- Storage requirements
- CDN strategy (if applicable)

### 6.4 Deployment
- CI/CD pipeline description
- Environment strategy (dev, staging, prod)
- Deployment frequency
- Rollback procedures

## 7. Assumptions and Dependencies
### 7.1 Assumptions
- List all assumptions made
- Impact if assumption is invalid
- Validation plan for each assumption

### 7.2 Dependencies
- External dependencies (third-party services, APIs)
- Internal dependencies (other projects, teams)
- Resource dependencies (people, budget, tools)
- Timeline dependencies

## 8. Success Metrics and KPIs
### 8.1 Business Metrics
- Revenue impact (e.g., +$500K annual revenue)
- Cost savings (e.g., -$200K operational costs)
- User adoption (e.g., 80% of target users within 6 months)
- Customer satisfaction (e.g., NPS score > 50)

### 8.2 Technical Metrics
- System performance (response time, uptime)
- Code quality (test coverage, bug rate)
- Deployment frequency
- Mean time to recovery (MTTR)

### 8.3 Measurement Plan
- How metrics will be collected
- Reporting frequency
- Responsible parties
- Dashboard/tool used

## 9. Risks and Mitigation
Create a table with: Risk, Probability, Impact, Mitigation Strategy, Owner

## 10. Timeline and Milestones
Create a table with: Phase, Milestone, Deliverables, Target Date

## 11. Budget and Resources
### 11.1 Budget Breakdown
- Development costs
- Infrastructure costs
- Third-party services costs
- Contingency (10-20%)
- Total budget

### 11.2 Resource Requirements
- Team composition
- Duration for each role
- External resources needed

## 12. Approval and Sign-off
Create a table with: Role, Name, Signature, Date

## 13. Appendices
### Appendix A: Glossary
- Define all technical terms and acronyms

### Appendix B: References
- Related documents
- External resources
- Standards and guidelines

### Appendix C: Change Log
Create a table with: Version, Date, Author, Changes

**FORMATTING REQUIREMENTS:**
- Use ## for main sections, ### for subsections
- Add blank line after each heading
- Use tables for structured data
- Use bullet points for lists
- Use numbered lists for sequential steps
- Bold important terms on first use
- Use code blocks for technical specifications

**QUALITY CHECKLIST:**
Before finalizing, ensure:
✓ All sections are complete and detailed
✓ No generic or vague statements
✓ All metrics are quantified
✓ All stakeholders are identified
✓ All risks have mitigation strategies
✓ Timeline is realistic and detailed
✓ Budget is comprehensive
✓ Technical specifications are clear
✓ Formatting is consistent
✓ Document is professional and error-free
"""

# ==============================================================================
# SYSTEM AND USER MESSAGE TEMPLATES
# ==============================================================================

BRD_SYSTEM_MSG = """You are an expert Business Analyst with 15+ years of experience creating Business Requirements Documents for enterprise software projects. You understand SDLC processes, stakeholder management, and technical documentation standards."""

BRD_USER_MSG = """Using the below context, generate a comprehensive, professional Business Requirements Document.

**PROJECT CONTEXT:**
```
{CONTEXT}
```

**INSTRUCTIONS:**
{CONTENT_INSTRUCTION}

**OUTPUT REQUIREMENTS:**
- Create output in markdown format
- Use professional business language
- Be specific and detailed
- Include concrete examples and metrics
- Ensure all sections are complete
- Follow the structure exactly as specified

{REF_DOC}
"""

BRD_REF_DOC = """**REFERENCE DOCUMENT:**
Use the below {IN_TYPE} as reference to generate the Business Requirements Document.
```
{REF_DOC_CONTENT}
```
"""

# ==============================================================================
# CONTEXT VALIDATION
# ==============================================================================

def validate_brd_context(context):
    """
    Validate that context has minimum required information for quality BRD
    """
    if not context or len(str(context).strip()) < 100:
        return False, "Context is too short. Please provide detailed project information."
    
    # Check for key information
    context_lower = str(context).lower()
    has_project_info = any(keyword in context_lower for keyword in ['project', 'system', 'application', 'platform'])
    has_objective = any(keyword in context_lower for keyword in ['objective', 'goal', 'purpose', 'aim'])
    
    if not has_project_info:
        return False, "Context should include project/system name and description."
    
    if not has_objective:
        return False, "Context should include business objectives or goals."
    
    return True, "Context validation passed"

# ==============================================================================
# OUTPUT VALIDATION
# ==============================================================================

def validate_brd_output(brd_text):
    """
    Validate that generated BRD meets quality standards
    """
    required_sections = [
        "executive summary",
        "introduction",
        "project overview",
        "functional requirements",
        "non-functional requirements",
        "technical design",
        "assumptions",
        "success metrics",
        "risks"
    ]
    
    brd_lower = brd_text.lower()
    missing_sections = [s for s in required_sections if s not in brd_lower]
    
    if missing_sections:
        return False, f"Missing sections: {', '.join(missing_sections)}"
    
    if len(brd_text) < 3000:
        return False, "BRD is too short. Should be at least 3000 characters."
    
    return True, "BRD validation passed"

# ==============================================================================
# USAGE EXAMPLE
# ==============================================================================

"""
EXAMPLE USAGE:
--------------

from app.DocumentProcessor.brd_prompt_professional import (
    PROFESSIONAL_BRD_PROMPT,
    BRD_SYSTEM_MSG,
    BRD_USER_MSG,
    validate_brd_context,
    validate_brd_output
)

# Validate context
is_valid, message = validate_brd_context(user_context)
if not is_valid:
    print(f"Context validation failed: {message}")
    
# Build prompt
full_prompt = BRD_USER_MSG.format(
    CONTEXT=user_context,
    CONTENT_INSTRUCTION=PROFESSIONAL_BRD_PROMPT,
    REF_DOC=""
)

# Generate BRD
response = llm_call(BRD_SYSTEM_MSG, full_prompt)

# Validate output
is_valid, message = validate_brd_output(response)
if not is_valid:
    print(f"BRD validation failed: {message}")
"""
