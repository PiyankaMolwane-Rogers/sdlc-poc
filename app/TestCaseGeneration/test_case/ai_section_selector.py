"""
AI-Based Section Selector for Test Case Generation
Uses LLM to intelligently select relevant sections from documents
"""

from app.ModelAdapter.azure.views import azure_adapter_view
import json
import re
from .dynamic_helpers import _extract_context_terms, _split_document_into_sections, _calculate_section_relevance, _validate_sections_against_context, _generate_dynamic_prompt

def ai_select_relevant_sections(full_document_text: str, context: str = "") -> list:
    """Dynamic AI section selector with comprehensive debugging"""
    
    print(f"\n🔍 [AI_SELECTOR_DEBUG] Starting AI section selection")
    print(f"   Document length: {len(full_document_text)} chars")
    print(f"   Context length: {len(context)} chars")
    print(f"   Context preview: {context[:100]}...")
    
    if not full_document_text or len(full_document_text.strip()) < 10:
        print("❌ [AI_SELECTOR_DEBUG] No document content - creating dynamic default sections")
        return _create_dynamic_default_sections(context, full_document_text)
    
    # Truncate large documents
    if len(full_document_text) > 8000:
        print(f"✂️ [AI_SELECTOR_DEBUG] Truncating document from {len(full_document_text)} to 8000 chars")
        full_document_text = full_document_text[:8000] + "... [content truncated]"
    
    try:
        import time
        import random
        
        # Create unique prompt to avoid cache
        unique_id = f"{int(time.time())}_{random.randint(1000,9999)}"
        
        # Extract key terms from context dynamically
        print(f"🔍 [AI_SELECTOR_DEBUG] Extracting context terms...")
        context_terms = _extract_context_terms(context)
        print(f"   Extracted terms: {context_terms[:10]}..." if len(context_terms) > 10 else f"   Extracted terms: {context_terms}")
        
        prompt = f"""
DYNAMIC DOCUMENT ANALYSIS REQUEST #{unique_id}

CONTEXT: {context}

KEY TERMS FROM CONTEXT: {', '.join(context_terms)}

DOCUMENT CONTENT:
{full_document_text}

TASK: Analyze the document and identify sections that are RELEVANT to the context.

RULES:
1. ONLY select sections that contain information related to the context terms
2. DO NOT create sections that don't exist in the document
3. DO NOT use hardcoded assumptions about domains or portals
4. Base selections ONLY on actual document content that matches the context
5. If document content doesn't match context, return fewer but relevant sections

Return sections in JSON format:
[{{"heading": "Actual Section Name from Document", "content": "Relevant content from document", "confidence_score": 90, "relevance_reason": "Why this section matches the context"}}]
"""
        
        print(f"🤖 [AI_SELECTOR_DEBUG] Sending dynamic analysis request #{unique_id}")
        print(f"   Prompt length: {len(prompt)} chars")
        
        ai_response = azure_adapter_view(prompt)
        
        print(f"📝 [AI_SELECTOR_DEBUG] AI Response received")
        print(f"   Response length: {len(ai_response) if ai_response else 0} chars")
        print(f"   Response preview: {ai_response[:200] if ai_response else 'None'}...")
        
        if ai_response and len(ai_response) > 50 and "I need the document" not in ai_response:
            print(f"🔍 [AI_SELECTOR_DEBUG] Parsing AI response...")
            sections = _parse_ai_response_enhanced(ai_response)
            print(f"   Parsed sections count: {len(sections) if sections else 0}")
            
            if sections:
                print(f"🔍 [AI_SELECTOR_DEBUG] Validating sections against context...")
                # Validate sections against context
                validated_sections = _validate_sections_against_context(sections, context, context_terms)
                print(f"   Validated sections count: {len(validated_sections)}")
                
                if validated_sections:
                    print(f"✅ [AI_SELECTOR_DEBUG] AI extracted {len(validated_sections)} relevant sections")
                    for i, section in enumerate(validated_sections):
                        print(f"     Section {i+1}: {section.get('heading', 'No heading')}")
                    return validated_sections
                else:
                    print(f"❌ [AI_SELECTOR_DEBUG] No sections passed validation")
            else:
                print(f"❌ [AI_SELECTOR_DEBUG] Failed to parse AI response")
        else:
            print(f"❌ [AI_SELECTOR_DEBUG] AI response invalid or too short")
        
        print("🔄 [AI_SELECTOR_DEBUG] AI failed, using dynamic intelligent parsing...")
        return _dynamic_intelligent_parsing(full_document_text, context)
        
    except Exception as e:
        print(f"❌ [AI_SELECTOR_DEBUG] Exception occurred: {type(e).__name__}: {e}")
        import traceback
        print(f"   Traceback: {traceback.format_exc()}")
        return _dynamic_intelligent_parsing(full_document_text, context)

def _create_dynamic_default_sections(context, document_text=""):
    """Create dynamic default sections based on context analysis"""
    context_terms = _extract_context_terms(context)
    
    sections = []
    
    # Create sections based on context terms, not hardcoded values
    if context_terms:
        # Group related terms
        api_terms = [term for term in context_terms if 'api' in term.lower()]
        system_terms = [term for term in context_terms if any(sys in term.lower() for sys in ['system', 'service', 'platform'])]
        process_terms = [term for term in context_terms if any(proc in term.lower() for proc in ['process', 'flow', 'workflow'])]
        
        if api_terms:
            sections.append({
                'heading': f'{api_terms[0].title()} Testing',
                'content': f'Test {" and ".join(api_terms)} functionality based on requirements. Context: {context}',
                'confidence_score': 85,
                'reasoning': f'Context-driven section for {api_terms[0]}'
            })
        
        if system_terms:
            sections.append({
                'heading': f'{system_terms[0].title()} Integration',
                'content': f'Integration testing for {" and ".join(system_terms)}. Context: {context}',
                'confidence_score': 85,
                'reasoning': f'Context-driven section for {system_terms[0]}'
            })
    
    # If no specific terms found, create generic section
    if not sections:
        sections.append({
            'heading': 'Functional Testing',
            'content': f'Generate test cases based on provided requirements. Context: {context}',
            'confidence_score': 80,
            'reasoning': 'Generic section based on context'
        })
    
    return sections

def _dynamic_intelligent_parsing(document_text, context):
    """Dynamic intelligent parsing based on actual document content and context"""
    
    context_terms = _extract_context_terms(context)
    sections = []
    
    # Split document into potential sections
    doc_sections = _split_document_into_sections(document_text)
    
    # Analyze each document section for relevance to context
    for doc_section in doc_sections:
        relevance_score = _calculate_section_relevance(doc_section, context_terms)
        
        if relevance_score > 60:  # Only include relevant sections
            sections.append({
                'heading': doc_section['heading'],
                'content': doc_section['content'][:1000],  # Limit content
                'confidence_score': relevance_score,
                'reasoning': f'Document section relevant to context terms: {", ".join(context_terms[:3])}'
            })
    
    # If no relevant sections found, create context-based sections
    if not sections:
        sections = _create_dynamic_default_sections(context, document_text)
    
    return sections[:5]  # Limit to 5 sections

def _parse_ai_response_enhanced(response):
    """Enhanced AI response parsing"""
    import json
    import re
    
    try:
        # Clean response
        cleaned = response.strip()
        if cleaned.startswith('```json'):
            cleaned = cleaned[7:]
        if cleaned.endswith('```'):
            cleaned = cleaned[:-3]
        
        # Try direct JSON parse
        if cleaned.startswith('['):
            return json.loads(cleaned)
        
        # Extract JSON array
        json_match = re.search(r'\[.*?\]', response, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
            
    except Exception as e:
        print(f"JSON parse error: {e}")
    
    return []

def _intelligent_document_parsing(document_text, context):
    """Basic intelligent document parsing (legacy)"""
    return _comprehensive_intelligent_parsing(document_text, context)

def _parse_text_response(text_response: str) -> list:
    """
    Fallback parser for non-JSON AI responses
    """
    sections = []
    
    # Look for section patterns in text
    section_patterns = [
        r'Section:\s*(.+?)\n(.+?)(?=Section:|$)',
        r'Title:\s*(.+?)\n(.+?)(?=Title:|$)',
        r'\*\*(.+?)\*\*\n(.+?)(?=\*\*|$)'
    ]
    
    for pattern in section_patterns:
        matches = re.findall(pattern, text_response, re.DOTALL | re.IGNORECASE)
        for match in matches:
            if len(match) >= 2:
                sections.append({
                    "heading": match[0].strip(),
                    "content": match[1].strip()[:1000],  # Limit content
                    "reason": "AI identified as testable"
                })
                
    if sections:
        print(f"✅ Parsed {len(sections)} sections from text response")
    else:
        print("⚠️ Could not parse any sections from AI response")
        
    return sections

# ULTIMATE HELPER FUNCTIONS FOR PERFECT SECTION SELECTION

def _detect_document_type(text: str) -> str:
    """Detect document type for specialized processing"""
    text_lower = text.lower()
    if any(term in text_lower for term in ['api', 'endpoint', 'rest', 'json', 'http']):
        return "API_SPECIFICATION"
    elif any(term in text_lower for term in ['user story', 'acceptance criteria', 'as a user']):
        return "USER_STORIES"
    elif any(term in text_lower for term in ['test case', 'test scenario', 'verify', 'validate']):
        return "TEST_SCENARIOS"
    elif any(term in text_lower for term in ['architecture', 'design', 'system', 'component']):
        return "TECHNICAL_DESIGN"
    elif any(term in text_lower for term in ['requirement', 'shall', 'must', 'functional']):
        return "REQUIREMENTS"
    else:
        return "GENERAL_DOCUMENT"

def _detect_domain(text: str) -> str:
    """Advanced domain detection with human-level expertise"""
    text_lower = text.lower()
    
    # Financial Services - Think like a banking expert
    financial_indicators = ['banking', 'financial', 'payment', 'transaction', 'account', 'credit', 'debit', 'loan', 'mortgage', 'investment', 'portfolio', 'trading', 'forex', 'compliance', 'kyc', 'aml', 'pci', 'swift', 'ach', 'wire transfer', 'open banking', 'psd2', 'fintech', 'cryptocurrency', 'blockchain', 'digital wallet', 'mobile banking', 'atm', 'pos', 'merchant', 'acquirer', 'issuer', 'settlement', 'clearing', 'risk management', 'fraud detection', 'credit score', 'underwriting', 'regulatory', 'basel', 'sarbanes oxley']
    
    # Healthcare - Think like a medical systems expert
    healthcare_indicators = ['healthcare', 'medical', 'patient', 'clinical', 'hospital', 'physician', 'doctor', 'nurse', 'pharmacy', 'prescription', 'diagnosis', 'treatment', 'therapy', 'surgery', 'radiology', 'laboratory', 'pathology', 'ehr', 'emr', 'his', 'ris', 'pacs', 'hl7', 'fhir', 'dicom', 'hipaa', 'phi', 'medical device', 'fda', 'clinical trial', 'epidemiology', 'telemedicine', 'telehealth', 'genomics', 'biomarker', 'pharmaceutical', 'drug', 'medication', 'dosage', 'adverse event', 'medical record', 'health information', 'care plan', 'discharge', 'admission', 'billing', 'claims', 'icd', 'cpt', 'snomed']
    
    # E-commerce - Think like a retail technology expert
    ecommerce_indicators = ['ecommerce', 'retail', 'shopping', 'cart', 'order', 'product', 'catalog', 'inventory', 'warehouse', 'fulfillment', 'shipping', 'delivery', 'logistics', 'supply chain', 'vendor', 'supplier', 'marketplace', 'storefront', 'checkout', 'payment gateway', 'merchant account', 'pos system', 'barcode', 'sku', 'upc', 'pricing', 'discount', 'coupon', 'promotion', 'loyalty', 'rewards', 'customer service', 'return', 'refund', 'exchange', 'review', 'rating', 'recommendation', 'personalization', 'search', 'filter', 'category', 'brand', 'omnichannel', 'b2b', 'b2c', 'dropshipping']
    
    # Insurance - Think like an insurance systems expert
    insurance_indicators = ['insurance', 'policy', 'claim', 'premium', 'underwriting', 'actuarial', 'risk assessment', 'coverage', 'deductible', 'copay', 'beneficiary', 'policyholder', 'insured', 'insurer', 'reinsurance', 'broker', 'agent', 'adjuster', 'loss', 'damage', 'liability', 'property', 'casualty', 'life insurance', 'health insurance', 'auto insurance', 'home insurance', 'workers compensation', 'disability', 'annuity', 'pension', 'retirement', 'actuarial table', 'mortality', 'morbidity', 'catastrophe', 'natural disaster', 'fraud investigation', 'claims processing', 'policy administration', 'billing', 'commission']
    
    # Manufacturing - Think like an industrial systems expert
    manufacturing_indicators = ['manufacturing', 'production', 'assembly', 'factory', 'plant', 'machinery', 'equipment', 'automation', 'robotics', 'plc', 'scada', 'mes', 'erp', 'quality control', 'quality assurance', 'iso', 'lean', 'six sigma', 'kaizen', 'supply chain', 'procurement', 'sourcing', 'vendor management', 'bill of materials', 'bom', 'work order', 'production schedule', 'capacity planning', 'maintenance', 'preventive maintenance', 'downtime', 'oee', 'kpi', 'safety', 'compliance', 'environmental', 'waste management', 'energy efficiency']
    
    # Telecommunications - Think like a telecom expert
    telecom_indicators = ['telecommunications', 'telecom', 'network', 'cellular', 'mobile', 'wireless', 'broadband', 'fiber', 'cable', 'satellite', 'voip', 'sip', 'pbx', 'switching', 'routing', 'bandwidth', 'latency', 'throughput', 'qos', 'sla', 'network management', 'oss', 'bss', 'billing', 'provisioning', 'activation', 'subscriber', 'customer', 'service provider', 'carrier', 'operator', 'mvno', 'roaming', 'interconnect', 'peering', 'cdma', 'gsm', 'lte', '5g', 'spectrum', 'frequency', 'tower', 'base station']
    
    # Education - Think like an educational technology expert
    education_indicators = ['education', 'school', 'university', 'college', 'student', 'teacher', 'instructor', 'professor', 'course', 'curriculum', 'syllabus', 'lesson', 'assignment', 'homework', 'exam', 'test', 'quiz', 'grade', 'transcript', 'enrollment', 'registration', 'admission', 'scholarship', 'financial aid', 'tuition', 'lms', 'learning management', 'e-learning', 'online learning', 'distance education', 'virtual classroom', 'webinar', 'mooc', 'assessment', 'rubric', 'portfolio', 'competency', 'accreditation', 'certification']
    
    # Government - Think like a public sector expert
    government_indicators = ['government', 'public sector', 'federal', 'state', 'local', 'municipal', 'agency', 'department', 'ministry', 'bureau', 'office', 'citizen', 'resident', 'taxpayer', 'public service', 'social services', 'welfare', 'benefits', 'entitlement', 'tax', 'revenue', 'budget', 'appropriation', 'procurement', 'contract', 'vendor', 'compliance', 'regulation', 'policy', 'law', 'statute', 'ordinance', 'permit', 'license', 'registration', 'election', 'voting', 'democracy', 'transparency', 'accountability']
    
    # Calculate domain scores with weighted importance
    domain_scores = {
        'FINANCIAL_SERVICES': sum(3 if term in text_lower else 0 for term in financial_indicators[:20]) + sum(1 if term in text_lower else 0 for term in financial_indicators[20:]),
        'HEALTHCARE': sum(3 if term in text_lower else 0 for term in healthcare_indicators[:20]) + sum(1 if term in text_lower else 0 for term in healthcare_indicators[20:]),
        'ECOMMERCE': sum(3 if term in text_lower else 0 for term in ecommerce_indicators[:20]) + sum(1 if term in text_lower else 0 for term in ecommerce_indicators[20:]),
        'INSURANCE': sum(3 if term in text_lower else 0 for term in insurance_indicators[:20]) + sum(1 if term in text_lower else 0 for term in insurance_indicators[20:]),
        'MANUFACTURING': sum(2 if term in text_lower else 0 for term in manufacturing_indicators),
        'TELECOMMUNICATIONS': sum(2 if term in text_lower else 0 for term in telecom_indicators),
        'EDUCATION': sum(2 if term in text_lower else 0 for term in education_indicators),
        'GOVERNMENT': sum(2 if term in text_lower else 0 for term in government_indicators)
    }
    
    # Return domain with highest score, minimum threshold of 5
    max_domain = max(domain_scores.items(), key=lambda x: x[1])
    return max_domain[0] if max_domain[1] >= 5 else "GENERAL_BUSINESS"

def _assess_complexity(text: str) -> str:
    """Assess document complexity for processing strategy"""
    word_count = len(text.split())
    technical_terms = len([w for w in text.lower().split() if w in ['api', 'database', 'algorithm', 'protocol', 'interface', 'authentication', 'encryption']])
    
    if word_count > 10000 and technical_terms > 50:
        return "VERY_HIGH"
    elif word_count > 5000 and technical_terms > 25:
        return "HIGH"
    elif word_count > 2000 and technical_terms > 10:
        return "MEDIUM"
    else:
        return "LOW"

def _generate_context_specific_rules(context: str) -> str:
    """Generate human-expert-level specialized rules based on user context"""
    if not context:
        return "No specific context provided - applying comprehensive general testing principles"
    
    context_lower = context.lower()
    rules = []
    
    # Security Expert Thinking
    if any(term in context_lower for term in ['security', 'auth', 'encryption', 'vulnerability', 'penetration', 'cyber']):
        rules.extend([
            "• SECURITY EXPERT MODE: Think like a cybersecurity professional with 15+ years experience",
            "• CRITICAL PRIORITY: Authentication mechanisms (OAuth, SAML, JWT, MFA, SSO, biometrics)",
            "• CRITICAL PRIORITY: Authorization controls (RBAC, ABAC, ACL, privilege escalation, least privilege)",
            "• CRITICAL PRIORITY: Encryption standards (AES, RSA, TLS/SSL, end-to-end encryption, key management)",
            "• CRITICAL PRIORITY: Input validation (SQL injection, XSS, CSRF, buffer overflow, sanitization)",
            "• CRITICAL PRIORITY: Session management (timeout, hijacking, fixation, secure cookies)",
            "• INCLUDE: Vulnerability assessments, penetration testing scenarios, security audits",
            "• INCLUDE: Compliance requirements (SOX, PCI-DSS, GDPR, HIPAA, ISO 27001)",
            "• INCLUDE: Threat modeling, risk assessment, security monitoring, incident response",
            "• EXCLUDE: Basic functional tests unless they have security implications"
        ])
    
    # API Expert Thinking
    if any(term in context_lower for term in ['api', 'rest', 'soap', 'graphql', 'endpoint', 'microservice']):
        rules.extend([
            "• API EXPERT MODE: Think like a senior API architect with deep integration experience",
            "• CRITICAL PRIORITY: Endpoint definitions (HTTP methods, URL patterns, resource naming)",
            "• CRITICAL PRIORITY: Request/Response formats (JSON schema, XML validation, content types)",
            "• CRITICAL PRIORITY: Status codes (2xx success, 4xx client errors, 5xx server errors)",
            "• CRITICAL PRIORITY: Authentication (API keys, OAuth tokens, JWT, basic auth)",
            "• CRITICAL PRIORITY: Rate limiting (throttling, quotas, burst limits, backoff strategies)",
            "• INCLUDE: API versioning, backward compatibility, deprecation strategies",
            "• INCLUDE: Error handling, timeout scenarios, retry mechanisms, circuit breakers",
            "• INCLUDE: Documentation standards (OpenAPI, Swagger, Postman collections)",
            "• INCLUDE: Integration patterns, webhook handling, async processing"
        ])
    
    # Performance Expert Thinking
    if any(term in context_lower for term in ['performance', 'load', 'stress', 'scalability', 'throughput', 'latency']):
        rules.extend([
            "• PERFORMANCE EXPERT MODE: Think like a performance engineer with enterprise-scale experience",
            "• CRITICAL PRIORITY: Response time requirements (p50, p95, p99 percentiles)",
            "• CRITICAL PRIORITY: Throughput specifications (requests per second, transactions per minute)",
            "• CRITICAL PRIORITY: Scalability limits (concurrent users, data volume, geographic distribution)",
            "• CRITICAL PRIORITY: Resource utilization (CPU, memory, disk I/O, network bandwidth)",
            "• CRITICAL PRIORITY: Caching strategies (CDN, application cache, database cache)",
            "• INCLUDE: Load testing scenarios, stress testing, endurance testing, spike testing",
            "• INCLUDE: Performance monitoring, alerting thresholds, SLA definitions",
            "• INCLUDE: Bottleneck identification, capacity planning, auto-scaling triggers"
        ])
    
    # Integration Expert Thinking
    if any(term in context_lower for term in ['integration', 'interface', 'connector', 'middleware', 'etl', 'data flow']):
        rules.extend([
            "• INTEGRATION EXPERT MODE: Think like a systems integration architect",
            "• CRITICAL PRIORITY: Data flow mappings (field transformations, format conversions)",
            "• CRITICAL PRIORITY: Interface contracts (message schemas, protocol specifications)",
            "• CRITICAL PRIORITY: Error handling (retry logic, dead letter queues, compensation)",
            "• CRITICAL PRIORITY: Transaction management (ACID properties, distributed transactions)",
            "• INCLUDE: Third-party service dependencies, external API integrations",
            "• INCLUDE: Message queuing, event streaming, pub/sub patterns",
            "• INCLUDE: Data synchronization, consistency checks, reconciliation processes"
        ])
    
    # User Experience Expert Thinking
    if any(term in context_lower for term in ['user', 'ui', 'ux', 'interface', 'usability', 'accessibility']):
        rules.extend([
            "• UX EXPERT MODE: Think like a user experience researcher and interaction designer",
            "• CRITICAL PRIORITY: User workflows (happy paths, edge cases, error recovery)",
            "• CRITICAL PRIORITY: Accessibility compliance (WCAG 2.1, screen readers, keyboard navigation)",
            "• CRITICAL PRIORITY: Cross-browser compatibility (Chrome, Firefox, Safari, Edge)",
            "• CRITICAL PRIORITY: Responsive design (mobile, tablet, desktop breakpoints)",
            "• INCLUDE: User acceptance criteria, usability testing scenarios",
            "• INCLUDE: Form validation, input handling, feedback mechanisms",
            "• INCLUDE: Navigation patterns, information architecture, content strategy"
        ])
    
    # Data Expert Thinking
    if any(term in context_lower for term in ['data', 'database', 'sql', 'analytics', 'reporting', 'etl']):
        rules.extend([
            "• DATA EXPERT MODE: Think like a senior data engineer and database architect",
            "• CRITICAL PRIORITY: Data validation rules (constraints, referential integrity, business rules)",
            "• CRITICAL PRIORITY: CRUD operations (Create, Read, Update, Delete with proper validation)",
            "• CRITICAL PRIORITY: Transaction handling (isolation levels, deadlock prevention, rollback scenarios)",
            "• CRITICAL PRIORITY: Data migration (schema changes, data transformation, rollback procedures)",
            "• INCLUDE: Query performance, indexing strategies, database optimization",
            "• INCLUDE: Backup and recovery procedures, disaster recovery testing",
            "• INCLUDE: Data privacy compliance, encryption at rest, audit trails"
        ])
    
    # Mobile Expert Thinking
    if any(term in context_lower for term in ['mobile', 'ios', 'android', 'app', 'device']):
        rules.extend([
            "• MOBILE EXPERT MODE: Think like a mobile application architect",
            "• CRITICAL PRIORITY: Platform-specific behaviors (iOS vs Android differences)",
            "• CRITICAL PRIORITY: Device compatibility (screen sizes, OS versions, hardware capabilities)",
            "• CRITICAL PRIORITY: Offline functionality (data synchronization, conflict resolution)",
            "• CRITICAL PRIORITY: Battery optimization (background processing, network efficiency)",
            "• INCLUDE: Push notifications, deep linking, app store compliance",
            "• INCLUDE: Touch interactions, gesture handling, orientation changes"
        ])
    
    # DevOps Expert Thinking
    if any(term in context_lower for term in ['deployment', 'devops', 'ci/cd', 'infrastructure', 'cloud']):
        rules.extend([
            "• DEVOPS EXPERT MODE: Think like a site reliability engineer",
            "• CRITICAL PRIORITY: Deployment procedures (blue-green, canary, rolling updates)",
            "• CRITICAL PRIORITY: Infrastructure as code (Terraform, CloudFormation, Ansible)",
            "• CRITICAL PRIORITY: Monitoring and alerting (metrics, logs, traces, SLIs/SLOs)",
            "• CRITICAL PRIORITY: Disaster recovery (RTO/RPO requirements, backup strategies)",
            "• INCLUDE: Container orchestration, service mesh, auto-scaling policies",
            "• INCLUDE: Security scanning, vulnerability management, compliance automation"
        ])
    
    return "\n".join(rules) if rules else "GENERAL EXPERT MODE: Comprehensive functional testing with business logic focus"

def _smart_chunk_document(text: str, chunk_size: int = 18000) -> list:
    """Intelligently chunk large documents preserving section boundaries"""
    # Try to split on section boundaries first
    section_markers = ['\n# ', '\n## ', '\n### ', '\n1.', '\n2.', '\n3.', '\nSection', '\nChapter']
    
    chunks = []
    current_chunk = ""
    
    lines = text.split('\n')
    for line in lines:
        if len(current_chunk + line) > chunk_size:
            if current_chunk:
                chunks.append(current_chunk)
                current_chunk = line
            else:
                # Line too long, force split
                chunks.append(line[:chunk_size])
                current_chunk = line[chunk_size:]
        else:
            current_chunk += "\n" + line
    
    if current_chunk:
        chunks.append(current_chunk)
    
    return chunks

def _process_document_chunk(chunk: str, context: str) -> list:
    """Process individual document chunk"""
    # Simplified processing for chunks
    chunk_prompt = f"""
Analyze this document section and return testable sections in JSON format:

CONTEXT: {context}

SECTION:
{chunk}

Return only sections that need test cases in JSON format:
[{{"heading": "title", "content": "content", "confidence_score": 95}}]
"""
    
    try:
        response = azure_adapter_view(chunk_prompt)
        return _parse_ai_response_ultimate(response)
    except:
        return []

def _parse_ai_response_ultimate(ai_response: str) -> list:
    """Ultimate AI response parser with multiple fallback strategies"""
    return _parse_ai_response_enhanced(ai_response)

def _parse_structured_text_ultimate(text: str) -> list:
    """Parse non-JSON structured text responses"""
    sections = []
    
    # Multiple parsing patterns
    patterns = [
        r'heading["\s]*:["\s]*([^"\n]+)["\s]*.*?content["\s]*:["\s]*([^"]+)',
        r'Section:\s*(.+?)\nContent:\s*(.+?)(?=Section:|$)',
        r'\*\*(.+?)\*\*\n(.+?)(?=\*\*|$)',
        r'Title:\s*(.+?)\n(.+?)(?=Title:|$)'
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, text, re.DOTALL | re.IGNORECASE)
        for match in matches:
            if len(match) >= 2:
                sections.append({
                    "heading": match[0].strip(),
                    "content": match[1].strip()[:2000],
                    "confidence_score": 85,
                    "reasoning": "Parsed from structured text"
                })
    
    return sections

# VALIDATOR REMOVED - AI Expert Analysis is Trusted
# The AI acts as domain expert with years of experience
# No need for fixed keyword validation that limits adaptability

def _calculate_validation_score(heading: str, content: str, context: str) -> int:
    """Calculate validation score for section relevance"""
    score = 0
    
    heading_lower = heading.lower()
    content_lower = content.lower()
    context_lower = context.lower() if context else ""
    
    # Positive indicators
    positive_terms = ['requirement', 'specification', 'api', 'function', 'behavior', 'rule', 'validation', 'security', 'authentication', 'authorization', 'workflow', 'process', 'algorithm', 'interface', 'integration', 'performance']
    
    # Negative indicators
    negative_terms = ['introduction', 'overview', 'background', 'history', 'team', 'organization', 'budget', 'timeline', 'glossary', 'definition', 'reference', 'appendix', 'acknowledgment', 'legal', 'disclaimer']
    
    # Score based on positive terms
    for term in positive_terms:
        if term in heading_lower:
            score += 15
        if term in content_lower:
            score += 5
    
    # Penalize negative terms
    for term in negative_terms:
        if term in heading_lower:
            score -= 20
        if term in content_lower:
            score -= 10
    
    # Context matching bonus
    if context_lower:
        context_words = context_lower.split()
        for word in context_words:
            if len(word) > 3 and word in content_lower:
                score += 10
    
    # Content quality indicators
    if 'shall' in content_lower or 'must' in content_lower or 'will' in content_lower:
        score += 20
    
    if len(content) > 200:
        score += 10
    
    if any(char.isdigit() for char in content):  # Contains specifications/numbers
        score += 5
    
    return max(0, min(100, score))

def _emergency_intelligent_fallback(text: str, context: str) -> list:
    """Emergency fallback when AI completely fails"""
    print("🚨 Using emergency intelligent fallback")
    return _intelligent_document_parsing(text, context)

def _get_domain_expert_persona(domain: str) -> str:
    """Get human expert persona for specific domain"""
    personas = {
        'FINANCIAL_SERVICES': """
🏦 FINANCIAL SERVICES EXPERT PERSONA:
You are a Senior Banking Systems Architect with 20+ years at JPMorgan Chase, Wells Fargo, and Goldman Sachs.
Expertise: Core banking, payment processing, regulatory compliance (PCI-DSS, SOX, Basel III, PSD2)
Thinking: "Every transaction must be auditable, every API must be PCI compliant, every user action needs fraud detection"
Focus: Risk management, regulatory compliance, transaction integrity, security controls, audit trails
Critical Areas: Authentication (MFA mandatory), Authorization (role-based), Encryption (end-to-end), Fraud detection""",
        
        'HEALTHCARE': """
🏥 HEALTHCARE EXPERT PERSONA:
You are a Chief Medical Informatics Officer with 15+ years at Mayo Clinic and Johns Hopkins.
Expertise: EHR systems, HIPAA compliance, HL7/FHIR standards, medical device integration, clinical workflows
Thinking: "Patient safety is paramount, data privacy is non-negotiable, interoperability is essential"
Focus: Patient safety, data privacy (PHI protection), clinical decision support, regulatory compliance (FDA, HIPAA)
Critical Areas: Patient identification, medication management, clinical alerts, audit logging, data encryption""",
        
        'ECOMMERCE': """
🛍️ ECOMMERCE EXPERT PERSONA:
You are a VP of Engineering at Amazon with deep e-commerce platform experience.
Expertise: High-scale retail systems, payment processing, inventory management, customer experience optimization
Thinking: "Conversion rate is king, page load time is critical, checkout flow must be frictionless"
Focus: User experience, performance optimization, payment security, inventory accuracy, order fulfillment
Critical Areas: Shopping cart persistence, payment processing, inventory synchronization, recommendation engines""",
        
        'INSURANCE': """
🛡️ INSURANCE EXPERT PERSONA:
You are a Chief Technology Officer at State Farm with actuarial and claims processing expertise.
Expertise: Policy administration, claims processing, underwriting systems, regulatory compliance, risk assessment
Thinking: "Risk assessment accuracy determines profitability, claims processing speed affects customer satisfaction"
Focus: Actuarial calculations, claims workflow, policy lifecycle, regulatory reporting, fraud detection
Critical Areas: Premium calculations, claims validation, policy renewals, regulatory compliance, risk scoring""",
        
        'MANUFACTURING': """
🏭 MANUFACTURING EXPERT PERSONA:
You are a Director of Manufacturing IT at General Electric with Industry 4.0 expertise.
Expertise: MES systems, SCADA, IoT integration, quality management, supply chain optimization
Thinking: "Downtime costs millions, quality defects damage reputation, safety is non-negotiable"
Focus: Production efficiency, quality control, safety compliance, equipment maintenance, supply chain integration
Critical Areas: Production scheduling, quality checkpoints, equipment monitoring, safety interlocks""",
        
        'TELECOMMUNICATIONS': """
📶 TELECOMMUNICATIONS EXPERT PERSONA:
You are a Network Architecture Director at Verizon with 5G and network management expertise.
Expertise: Network infrastructure, OSS/BSS systems, service provisioning, network optimization, customer management
Thinking: "Network reliability is everything, latency affects user experience, scalability enables growth"
Focus: Network performance, service quality, customer provisioning, billing accuracy, network security
Critical Areas: Service activation, network monitoring, billing systems, customer authentication, QoS management"""
    }
    
    return personas.get(domain, """
🏢 GENERAL BUSINESS EXPERT PERSONA:
You are a Senior Enterprise Architect with cross-industry experience at Fortune 500 companies.
Expertise: Enterprise systems integration, business process optimization, technology strategy
Thinking: "Business value drives technology decisions, user experience determines adoption, security enables trust"
Focus: Business process efficiency, system integration, user experience, data integrity, security compliance
Critical Areas: Business logic validation, data consistency, user workflows, system integration points""")

def _get_document_type_expertise(doc_type: str) -> str:
    """Get specialized expertise for document type"""
    expertise = {
        'API_SPECIFICATION': """
🔌 API SPECIFICATION EXPERT APPROACH:
• Focus on endpoint definitions, request/response schemas, authentication methods
• Prioritize error handling, status codes, rate limiting, versioning strategies
• Include security considerations, input validation, output sanitization
• Test data contracts, backward compatibility, integration scenarios
• Exclude general documentation, examples without specifications""",
        
        'USER_STORIES': """
📝 USER STORIES EXPERT APPROACH:
• Focus on acceptance criteria, user workflows, business value delivery
• Prioritize user interactions, system responses, edge cases, error scenarios
• Include role-based access, user permissions, data validation rules
• Test user journey completeness, business rule enforcement
• Exclude story background, team discussions, estimation details""",
        
        'TECHNICAL_DESIGN': """
🏧 TECHNICAL DESIGN EXPERT APPROACH:
• Focus on system architecture, component interactions, data flows
• Prioritize integration points, performance requirements, scalability considerations
• Include security architecture, deployment strategies, monitoring approaches
• Test system boundaries, failure modes, recovery procedures
• Exclude design rationale, alternative approaches, historical context""",
        
        'REQUIREMENTS': """
📊 REQUIREMENTS EXPERT APPROACH:
• Focus on functional requirements, business rules, compliance needs
• Prioritize measurable criteria, acceptance conditions, validation rules
• Include non-functional requirements with testable metrics
• Test requirement completeness, consistency, traceability
• Exclude requirement sources, stakeholder opinions, future considerations"""
    }
    
    return expertise.get(doc_type, """
📄 GENERAL DOCUMENT EXPERT APPROACH:
• Focus on actionable specifications, measurable requirements, testable behaviors
• Prioritize system functionality, user interactions, business processes
• Include validation rules, error conditions, integration points
• Test functional completeness, business logic accuracy
• Exclude background information, explanatory content, reference materials""")

def _get_complexity_strategy(complexity: str) -> str:
    """Get strategy for handling document complexity"""
    strategies = {
        'VERY_HIGH': """
🔥 VERY HIGH COMPLEXITY STRATEGY:
• Use advanced pattern recognition for technical specifications
• Apply domain-specific terminology understanding
• Focus on critical path functionality and high-risk areas
• Prioritize integration points and system boundaries
• Use confidence scoring >95% for inclusion decisions""",
        
        'HIGH': """
🔴 HIGH COMPLEXITY STRATEGY:
• Apply structured analysis with technical depth
• Focus on core functionality and key business processes
• Include detailed technical specifications and algorithms
• Use confidence scoring >90% for inclusion decisions""",
        
        'MEDIUM': """
🟡 MEDIUM COMPLEXITY STRATEGY:
• Balance technical detail with business functionality
• Focus on user-facing features and business logic
• Include clear functional requirements and workflows
• Use confidence scoring >85% for inclusion decisions""",
        
        'LOW': """
🟢 LOW COMPLEXITY STRATEGY:
• Focus on straightforward functional requirements
• Prioritize user interactions and basic business rules
• Include simple workflows and validation scenarios
• Use confidence scoring >80% for inclusion decisions"""
    }
    
    return strategies.get(complexity, strategies['MEDIUM'])

def _deduplicate_sections(sections: list) -> list:
    """Remove duplicate sections from multiple chunks"""
    seen_headings = set()
    unique_sections = []
    
    for section in sections:
        heading = section.get('heading', '').lower().strip()
        if heading not in seen_headings:
            seen_headings.add(heading)
            unique_sections.append(section)
    
    return unique_sections

def convert_ai_sections_to_standard_format(ai_sections: list) -> list:
    """
    Convert AI-selected sections to standard format expected by existing code
    """
    standard_sections = []
    
    for section in ai_sections:
        if isinstance(section, dict) and 'heading' in section and 'content' in section:
            # Split content into paragraphs
            content = section.get('content', '')
            paragraphs = [p.strip() for p in content.split('\n') if p.strip()]
            
            # Add metadata for debugging
            heading = section.get('heading', 'Unknown Section')
            confidence = section.get('confidence_score', 0)
            reasoning = section.get('reasoning', 'AI selected')
            
            print(f"✅ Including section: {heading} (confidence: {confidence}%) - {reasoning}")
            
            standard_sections.append({
                'heading': heading,
                'paragraphs': paragraphs if paragraphs else [content],
                'ai_metadata': {
                    'confidence_score': confidence,
                    'reasoning': reasoning,
                    'test_types': section.get('test_types', []),
                    'priority': section.get('priority', 'medium')
                }
            })
    
    return standard_sections