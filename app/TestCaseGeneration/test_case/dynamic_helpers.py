"""
Dynamic helper functions for AI section selector
"""
import re

def _extract_context_terms(context):
    """UNIVERSAL context extraction - covers ALL domains and ALL testable patterns"""
    if not context:
        return []
    
    context_lower = context.lower()
    original_context = context
    extracted_terms = set()  # Use set to avoid duplicates
    
    # ========== COMPREHENSIVE DOMAIN COVERAGE ==========
    
    # 1. TECHNOLOGY & SOFTWARE PATTERNS
    tech_patterns = [
        # APIs & Web Services
        r'\b\w*(?:api|rest|soap|graphql|endpoint|microservice|webhook|rpc|grpc)\w*\b',
        # Authentication & Security
        r'\b\w*(?:auth|oauth|jwt|saml|sso|mfa|2fa|token|credential|certificate|ssl|tls|https|encryption|decrypt|hash|signature|key|pki)\w*\b',
        # Data & Formats
        r'\b\w*(?:json|xml|yaml|csv|sql|nosql|mongodb|redis|elasticsearch|kafka|avro|protobuf|parquet)\w*\b',
        # Protocols & Networks
        r'\b\w*(?:http|https|tcp|udp|ftp|sftp|smtp|pop|imap|dns|dhcp|vpn|firewall|proxy|load.?balancer)\w*\b',
        # Systems & Infrastructure
        r'\b\w*(?:server|client|database|cache|queue|broker|gateway|proxy|router|switch|container|docker|kubernetes|cloud|aws|azure|gcp)\w*\b',
        # Development & Testing
        r'\b\w*(?:test|unit|integration|e2e|performance|load|stress|security|penetration|automation|ci|cd|devops|pipeline)\w*\b'
    ]
    
    # 2. BUSINESS DOMAIN PATTERNS
    business_patterns = [
        # Financial Services
        r'\b\w*(?:bank|financial|payment|transaction|account|credit|debit|loan|mortgage|investment|trading|forex|compliance|kyc|aml|pci|swift|ach|wire|settlement|clearing|risk|fraud|underwriting|actuarial|premium|claim|policy)\w*\b',
        # Healthcare
        r'\b\w*(?:health|medical|patient|clinical|hospital|physician|doctor|nurse|pharmacy|prescription|diagnosis|treatment|therapy|surgery|radiology|laboratory|pathology|ehr|emr|his|ris|pacs|hl7|fhir|dicom|hipaa|phi|fda|clinical.?trial|telemedicine|genomics|pharmaceutical|drug|medication)\w*\b',
        # E-commerce & Retail
        r'\b\w*(?:ecommerce|retail|shopping|cart|order|product|catalog|inventory|warehouse|fulfillment|shipping|delivery|logistics|supply.?chain|vendor|supplier|marketplace|storefront|checkout|payment.?gateway|pos|barcode|sku|upc|pricing|discount|coupon|promotion|loyalty|rewards|return|refund|exchange)\w*\b',
        # Manufacturing & Industrial
        r'\b\w*(?:manufacturing|production|assembly|factory|plant|machinery|equipment|automation|robotics|plc|scada|mes|erp|quality.?control|quality.?assurance|iso|lean|six.?sigma|kaizen|procurement|sourcing|vendor.?management|bom|work.?order|production.?schedule|capacity.?planning|maintenance|preventive.?maintenance|downtime|oee|kpi|safety|environmental|waste.?management|energy.?efficiency)\w*\b',
        # Telecommunications
        r'\b\w*(?:telecom|network|cellular|mobile|wireless|broadband|fiber|cable|satellite|voip|sip|pbx|switching|routing|bandwidth|latency|throughput|qos|sla|network.?management|oss|bss|billing|provisioning|activation|subscriber|customer|service.?provider|carrier|operator|mvno|roaming|interconnect|peering|cdma|gsm|lte|5g|spectrum|frequency|tower|base.?station)\w*\b',
        # Education
        r'\b\w*(?:education|school|university|college|student|teacher|instructor|professor|course|curriculum|syllabus|lesson|assignment|homework|exam|test|quiz|grade|transcript|enrollment|registration|admission|scholarship|financial.?aid|tuition|lms|learning.?management|e-learning|online.?learning|distance.?education|virtual.?classroom|webinar|mooc|assessment|rubric|portfolio|competency|accreditation|certification)\w*\b',
        # Government & Public Sector
        r'\b\w*(?:government|public.?sector|federal|state|local|municipal|agency|department|ministry|bureau|office|citizen|resident|taxpayer|public.?service|social.?services|welfare|benefits|entitlement|tax|revenue|budget|appropriation|procurement|contract|vendor|compliance|regulation|policy|law|statute|ordinance|permit|license|registration|election|voting|democracy|transparency|accountability)\w*\b',
        # Insurance
        r'\b\w*(?:insurance|policy|claim|premium|underwriting|actuarial|risk.?assessment|coverage|deductible|copay|beneficiary|policyholder|insured|insurer|reinsurance|broker|agent|adjuster|loss|damage|liability|property|casualty|life.?insurance|health.?insurance|auto.?insurance|home.?insurance|workers.?compensation|disability|annuity|pension|retirement|actuarial.?table|mortality|morbidity|catastrophe|natural.?disaster|fraud.?investigation|claims.?processing|policy.?administration|commission)\w*\b',
        # Transportation & Logistics
        r'\b\w*(?:transportation|logistics|shipping|freight|cargo|delivery|warehouse|distribution|supply.?chain|fleet|vehicle|truck|rail|air|sea|port|terminal|customs|border|tracking|route|optimization|fuel|maintenance|driver|pilot|crew|passenger|ticket|reservation|schedule|delay|cancellation)\w*\b',
        # Energy & Utilities
        r'\b\w*(?:energy|utility|power|electricity|gas|water|oil|renewable|solar|wind|nuclear|coal|grid|transmission|distribution|meter|billing|consumption|efficiency|carbon|emission|sustainability|environmental|regulatory|safety|outage|maintenance|infrastructure)\w*\b'
    ]
    
    # 3. FUNCTIONAL PATTERNS (What can be tested)
    functional_patterns = [
        # User Actions
        r'\b\w*(?:user|customer|client|admin|operator|manager|analyst|developer|tester|login|logout|register|signup|signin|create|read|update|delete|crud|search|filter|sort|browse|navigate|click|select|input|submit|upload|download|export|import|print|save|cancel|confirm|approve|reject|validate|verify)\w*\b',
        # System Operations
        r'\b\w*(?:process|workflow|business.?process|operation|function|feature|module|component|service|method|procedure|algorithm|calculation|computation|transformation|conversion|migration|synchronization|replication|backup|restore|recovery|failover|scaling|monitoring|alerting|notification|reporting|analytics|dashboard|visualization)\w*\b',
        # Data Operations
        r'\b\w*(?:data|information|record|entity|object|model|schema|structure|format|validation|sanitization|normalization|aggregation|summarization|analysis|mining|warehouse|lake|pipeline|etl|elt|batch|stream|real.?time|historical|archive|retention|purge|cleanup)\w*\b',
        # Integration & Communication
        r'\b\w*(?:integration|interface|connector|adapter|bridge|gateway|proxy|middleware|message|queue|topic|event|notification|alert|email|sms|push|webhook|callback|synchronous|asynchronous|batch|real.?time|streaming|pub.?sub|request.?response|fire.?and.?forget)\w*\b',
        # Quality & Testing
        r'\b\w*(?:quality|testing|validation|verification|compliance|audit|review|inspection|assessment|evaluation|measurement|metric|kpi|sla|slo|performance|reliability|availability|scalability|security|usability|accessibility|compatibility|interoperability|maintainability|portability)\w*\b'
    ]
    
    # 4. TECHNICAL SPECIFICATIONS
    spec_patterns = [
        # Versions & Standards
        r'\bv?\d+\.\d+(?:\.\d+)?(?:\.\d+)?\b',  # Version numbers
        r'\b(?:iso|ieee|rfc|w3c|oasis|ietf|ansi|nist)[-\s]?\d+\b',  # Standards
        # Protocols & Formats
        r'\b(?:http|https|ftp|sftp|smtp|pop3|imap|dns|dhcp|snmp|ldap|oauth|saml|jwt|xml|json|yaml|csv|pdf|doc|xls|ppt)\b',
        # Programming & Markup
        r'\b(?:java|python|javascript|typescript|c#|c\+\+|php|ruby|go|rust|kotlin|scala|swift|html|css|sql|nosql|mongodb|redis|elasticsearch)\b',
        # Cloud & Infrastructure
        r'\b(?:aws|azure|gcp|docker|kubernetes|terraform|ansible|jenkins|gitlab|github|jira|confluence|slack|teams)\b'
    ]
    
    # 5. BUSINESS ENTITIES & OBJECTS
    entity_patterns = [
        # Common Business Objects
        r'\b\w*(?:customer|client|user|account|profile|contact|address|phone|email|organization|company|department|team|role|permission|group|category|type|status|state|condition|rule|policy|procedure|guideline|standard|requirement|specification|document|report|form|template|workflow|process|task|activity|event|incident|issue|ticket|request|order|invoice|receipt|payment|transaction|contract|agreement|license|subscription|membership|registration|enrollment|application|submission|approval|rejection|notification|alert|message|communication|feedback|review|rating|comment|note|attachment|file|folder|directory|repository|library|catalog|inventory|stock|product|service|offering|package|bundle|plan|option|feature|function|capability|skill|competency|qualification|certification|training|education|course|lesson|module|chapter|section|topic|subject|content|material|resource|asset|property|attribute|field|column|row|record|entry|item|element|component|part|piece|unit|measure|quantity|amount|value|price|cost|fee|charge|rate|percentage|ratio|proportion|fraction|decimal|number|count|total|sum|average|minimum|maximum|range|limit|threshold|boundary|constraint|validation|verification|check|test|trial|experiment|simulation|model|prototype|demo|example|sample|instance|case|scenario|situation|context|environment|setting|configuration|parameter|argument|variable|constant|default|option|choice|selection|preference|setting|property|attribute|characteristic|feature|quality|trait|aspect|dimension)\w*\b'
    ]
    
    # Apply all patterns
    all_patterns = tech_patterns + business_patterns + functional_patterns + spec_patterns + entity_patterns
    
    for pattern in all_patterns:
        matches = re.findall(pattern, context_lower, re.IGNORECASE)
        for match in matches:
            if len(match.strip()) > 2:
                extracted_terms.add(match.strip())
    
    # 6. EXTRACT PROPER NOUNS & ACRONYMS (from original case)
    proper_nouns = re.findall(r'\b[A-Z][A-Za-z]*(?:\s+[A-Z][A-Za-z]*)*\b', original_context)
    for noun in proper_nouns:
        if len(noun) > 2:
            extracted_terms.add(noun.lower())
    
    # 7. EXTRACT MULTI-WORD TECHNICAL PHRASES
    phrase_patterns = [
        r'\b(?:open\s+banking|api\s+gateway|third\s+party|developer\s+portal|user\s+interface|business\s+logic|data\s+flow|work\s+flow|use\s+case|test\s+case|user\s+story|acceptance\s+criteria|business\s+rule|validation\s+rule|error\s+handling|exception\s+handling|load\s+balancing|high\s+availability|disaster\s+recovery|business\s+continuity|change\s+management|configuration\s+management|version\s+control|source\s+control|quality\s+assurance|quality\s+control|performance\s+testing|security\s+testing|integration\s+testing|system\s+testing|user\s+acceptance\s+testing|end\s+to\s+end\s+testing)\b',
        r'\b\w+\s+(?:management|processing|handling|validation|verification|authentication|authorization|integration|implementation|configuration|administration|monitoring|reporting|analytics|optimization|automation|orchestration|synchronization|transformation|migration|deployment|provisioning|scaling|balancing)\b',
        r'\b(?:real\s+time|near\s+real\s+time|batch\s+processing|stream\s+processing|event\s+driven|message\s+driven|service\s+oriented|microservices\s+architecture|event\s+sourcing|command\s+query|domain\s+driven|test\s+driven|behavior\s+driven|data\s+driven|model\s+driven|contract\s+first|api\s+first|mobile\s+first|cloud\s+native|serverless|containerized|distributed|decentralized|federated|centralized)\b'
    ]
    
    for pattern in phrase_patterns:
        matches = re.findall(pattern, context_lower, re.IGNORECASE)
        for match in matches:
            extracted_terms.add(match.strip())
    
    # 8. INTELLIGENT NOISE FILTERING
    # Generic stop words
    stop_words = {
        'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 'can', 'had', 'her', 'was', 'one', 'our', 'out', 'day', 'get', 'has', 'him', 'his', 'how', 'its', 'may', 'new', 'now', 'old', 'see', 'two', 'who', 'boy', 'did', 'she', 'use', 'way', 'will', 'with', 'this', 'that', 'they', 'them', 'their', 'there', 'then', 'than', 'when', 'where', 'what', 'which', 'while', 'would', 'could', 'should', 'might', 'must', 'shall', 'will', 'can', 'may', 'do', 'does', 'did', 'have', 'has', 'had', 'be', 'is', 'am', 'are', 'was', 'were', 'been', 'being'
    }
    
    # Filter out meaningless fragments
    meaningless_patterns = [
        r'^[a-z]\s+api$',  # 's api', 'the api'
        r'^these\s+\w+$',  # 'these api'
        r'^\w{1,2}$',      # Single/double letters
        r'^\d+$',          # Pure numbers
        r'^[^a-zA-Z0-9]+$' # Only punctuation
    ]
    
    def is_meaningful_term(term):
        # Check against meaningless patterns
        for pattern in meaningless_patterns:
            if re.match(pattern, term.lower()):
                return False
        
        # Must have substantial content
        if len(term.strip()) < 3:
            return False
            
        # Must contain letters
        if not re.search(r'[a-zA-Z]', term):
            return False
            
        return True
    
    # Final filtering and scoring
    filtered_terms = []
    for term in extracted_terms:
        term_clean = term.strip().lower()
        if (len(term_clean) > 2 and 
            term_clean not in stop_words and 
            not term_clean.isdigit() and
            not all(c in '.,;:!?()[]{}"\'-_' for c in term_clean) and
            is_meaningful_term(term_clean)):
            filtered_terms.append(term_clean)
    
    # 9. INTELLIGENT SCORING & RANKING
    term_scores = {}
    for term in filtered_terms:
        score = 0
        
        # Frequency in context
        score += context_lower.count(term) * 3
        
        # Length bonus (longer terms usually more specific)
        score += min(len(term), 15)
        
        # Technical term bonuses
        tech_indicators = ['api', 'system', 'service', 'data', 'auth', 'test', 'valid', 'process', 'manage', 'config', 'monitor', 'report', 'analytic', 'security', 'performance', 'integration', 'interface', 'protocol', 'format', 'standard', 'compliance', 'audit', 'quality', 'automation', 'workflow', 'business', 'user', 'customer', 'account', 'transaction', 'payment', 'order', 'product', 'service', 'application', 'platform', 'framework', 'library', 'database', 'server', 'client', 'network', 'cloud', 'mobile', 'web', 'desktop']
        
        for indicator in tech_indicators:
            if indicator in term:
                score += 15
                break
        
        # Domain-specific bonuses
        if any(domain in term for domain in ['bank', 'health', 'medical', 'retail', 'ecommerce', 'manufacturing', 'telecom', 'education', 'government', 'insurance', 'transport', 'energy', 'utility']):
            score += 20
        
        # Multi-word phrase bonus
        if ' ' in term:
            score += 10
        
        # Version/standard bonus
        if re.search(r'\d+\.\d+|v\d+|iso|ieee|rfc', term):
            score += 12
        
        term_scores[term] = score
    
    # Return top 25 terms sorted by score
    sorted_terms = sorted(term_scores.items(), key=lambda x: x[1], reverse=True)
    return [term for term, score in sorted_terms[:25]]

def _split_document_into_sections(document_text):
    """Split document into logical sections"""
    if not document_text:
        return []
    
    sections = []
    
    # Try different section markers
    section_patterns = [
        r'\n#+\s+(.+?)\n(.*?)(?=\n#+|\Z)',  # Markdown headers
        r'\n(\d+\.?\s+.+?)\n(.*?)(?=\n\d+\.|\Z)',  # Numbered sections
        r'\n([A-Z][^.\n]{10,50})\n(.*?)(?=\n[A-Z][^.\n]{10,50}|\Z)',  # Title case headers
    ]
    
    for pattern in section_patterns:
        matches = re.findall(pattern, document_text, re.DOTALL)
        if matches:
            for heading, content in matches:
                if len(content.strip()) > 50:  # Only include substantial content
                    sections.append({
                        'heading': heading.strip(),
                        'content': content.strip()
                    })
            break
    
    # If no sections found, create one section from entire document
    if not sections:
        sections.append({
            'heading': 'Document Content',
            'content': document_text[:2000]  # Limit content
        })
    
    return sections

def _calculate_section_relevance(doc_section, context_terms):
    """Calculate how relevant a document section is to the context"""
    if not context_terms:
        return 50  # Default relevance
    
    heading = doc_section.get('heading', '').lower()
    content = doc_section.get('content', '').lower()
    
    score = 0
    
    # Check for context terms in heading (higher weight)
    for term in context_terms:
        if term in heading:
            score += 20
        if term in content:
            score += 5
    
    # Bonus for technical content
    technical_indicators = ['api', 'system', 'service', 'function', 'process', 'requirement', 'specification']
    for indicator in technical_indicators:
        if indicator in heading or indicator in content:
            score += 10
    
    return min(score, 100)  # Cap at 100

def _validate_sections_against_context(sections, context, context_terms):
    """Intelligently validate sections with adaptive scoring"""
    validated_sections = []
    
    # Create adaptive term groups based on context
    core_terms = [term for term in context_terms if len(term) > 4 and ' ' not in term]
    phrase_terms = [term for term in context_terms if ' ' in term]
    technical_terms = [term for term in context_terms if any(tech in term for tech in ['api', 'system', 'service', 'auth', 'data'])]
    
    for section in sections:
        heading = section.get('heading', '').lower()
        content = section.get('content', '').lower()
        section_text = f"{heading} {content}"
        
        relevance_score = 0
        
        # Core terms (high weight)
        for term in core_terms:
            if term in section_text:
                relevance_score += 3
        
        # Phrase terms (very high weight)
        for term in phrase_terms:
            if term in section_text:
                relevance_score += 5
        
        # Technical terms (medium weight)
        for term in technical_terms:
            if term in section_text:
                relevance_score += 2
        
        # Any context term match (low weight)
        for term in context_terms:
            if term in section_text:
                relevance_score += 1
        
        # Include if relevant or high confidence
        if relevance_score >= 2 or section.get('confidence_score', 0) > 85:
            section['relevance_score'] = relevance_score
            validated_sections.append(section)
    
    return validated_sections

def _generate_dynamic_prompt(context, document_text):
    """Generate dynamic prompt based on context and document"""
    context_terms = _extract_context_terms(context)
    
    prompt = f"""
CONTEXT: {context}

KEY TERMS: {', '.join(context_terms)}

DOCUMENT PREVIEW: {document_text[:1000]}...

TASK: Find sections in the document that relate to the context terms.
"""
    return prompt