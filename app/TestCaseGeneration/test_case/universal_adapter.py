"""
Universal domain adaptation for any input/context combination
"""
import re
from collections import Counter

class UniversalDomainAdapter:
    
    def analyze_context_domain(self, context, document_text=""):
        """Automatically detect domain and adapt processing"""
        combined_text = f"{context} {document_text[:2000]}".lower()
        
        # Comprehensive domain indicators with confidence scoring
        domain_indicators = {
            'financial_services': ['bank', 'payment', 'transaction', 'account', 'credit', 'loan', 'financial', 'money', 'currency', 'trading', 'investment', 'insurance', 'fintech', 'mortgage', 'securities'],
            'healthcare': ['patient', 'medical', 'health', 'clinical', 'hospital', 'doctor', 'treatment', 'diagnosis', 'medicine', 'therapy', 'pharmaceutical', 'telemedicine', 'ehr', 'hipaa', 'clinical_trial'],
            'retail_ecommerce': ['shop', 'cart', 'order', 'product', 'customer', 'retail', 'inventory', 'purchase', 'sale', 'marketplace', 'storefront', 'checkout', 'fulfillment', 'supply_chain'],
            'technology': ['software', 'system', 'application', 'platform', 'service', 'api', 'database', 'server', 'network', 'cloud', 'microservice', 'devops', 'cybersecurity', 'ai', 'ml'],
            'manufacturing': ['production', 'factory', 'assembly', 'quality', 'equipment', 'machinery', 'process', 'manufacturing', 'industrial', 'automation', 'robotics', 'lean', 'six_sigma'],
            'education': ['student', 'teacher', 'course', 'learning', 'education', 'school', 'university', 'training', 'curriculum', 'lms', 'e_learning', 'assessment', 'certification'],
            'government': ['citizen', 'public', 'government', 'agency', 'regulation', 'compliance', 'policy', 'administration', 'municipal', 'federal', 'state', 'local', 'public_service'],
            'transportation': ['vehicle', 'transport', 'logistics', 'shipping', 'delivery', 'fleet', 'route', 'cargo', 'freight', 'aviation', 'maritime', 'rail', 'tracking'],
            'telecommunications': ['network', 'mobile', 'wireless', 'broadband', 'fiber', 'voip', 'telecom', 'carrier', 'operator', 'spectrum', 'infrastructure', '5g', 'iot'],
            'energy_utilities': ['power', 'electricity', 'gas', 'water', 'energy', 'utility', 'grid', 'renewable', 'solar', 'wind', 'nuclear', 'smart_grid', 'meter'],
            'media_entertainment': ['content', 'media', 'streaming', 'video', 'audio', 'gaming', 'entertainment', 'broadcasting', 'publishing', 'digital_media'],
            'real_estate': ['property', 'real_estate', 'construction', 'building', 'facility', 'lease', 'rent', 'mortgage', 'property_management'],
            'agriculture': ['farming', 'agriculture', 'crop', 'livestock', 'food', 'agricultural', 'farm', 'harvest', 'irrigation', 'agtech'],
            'legal_compliance': ['legal', 'law', 'compliance', 'regulatory', 'audit', 'risk', 'governance', 'contract', 'litigation', 'intellectual_property'],
            'hr_workforce': ['hr', 'human_resources', 'employee', 'payroll', 'recruitment', 'hiring', 'performance', 'workforce', 'talent_management']
        }
        
        domain_scores = {}
        for domain, indicators in domain_indicators.items():
            score = sum(1 for indicator in indicators if indicator in combined_text)
            if score > 0:
                domain_scores[domain] = score
        
        # Return primary domain or 'general' if no clear match
        if domain_scores:
            primary_domain = max(domain_scores.items(), key=lambda x: x[1])[0]
            return primary_domain, domain_scores
        else:
            return 'general', {}
    
    def extract_testable_entities(self, context, document_text=""):
        """Extract entities that can be tested regardless of domain"""
        combined_text = f"{context} {document_text}"
        
        testable_entities = []
        
        # 1. Actions/Verbs (what can be tested)
        action_patterns = [
            r'\b(create|read|update|delete|add|remove|modify|validate|verify|check|process|generate|calculate|transform|convert|send|receive|authenticate|authorize|login|logout|register|search|filter|sort|export|import|backup|restore|sync|integrate|connect|disconnect|enable|disable|start|stop|pause|resume|cancel|approve|reject|submit|save|load|download|upload|install|uninstall|configure|setup|deploy|monitor|track|log|report|analyze|test|debug|troubleshoot)\w*\b'
        ]
        
        # 2. Objects/Nouns (what gets tested)
        object_patterns = [
            r'\b(user|customer|client|account|profile|order|product|service|item|record|data|information|file|document|report|message|notification|email|request|response|transaction|payment|invoice|receipt|contract|agreement|policy|rule|setting|configuration|parameter|option|feature|function|module|component|system|application|platform|interface|dashboard|form|field|button|link|menu|page|screen|window|dialog|popup|alert|error|warning|success|failure|status|state|condition|event|action|task|job|process|workflow|step|stage|phase|level|category|type|group|role|permission|access|right|privilege|security|authentication|authorization|session|token|key|certificate|license|subscription|membership|registration|enrollment|activation|deactivation|suspension|termination|renewal|expiration|validation|verification|approval|rejection|confirmation|cancellation|modification|update|change|revision|version|release|deployment|installation|configuration|setup|maintenance|support|help|assistance|guidance|instruction|tutorial|training|education|learning|knowledge|skill|competency|qualification|certification|assessment|evaluation|test|exam|quiz|survey|feedback|review|rating|comment|note|annotation|tag|label|category|classification|organization|structure|hierarchy|relationship|association|connection|link|reference|pointer|index|identifier|code|number|name|title|description|summary|abstract|content|text|message|communication|conversation|discussion|dialogue|chat|call|meeting|conference|presentation|demonstration|exhibition|display|show|view|preview|overview|detail|specification|requirement|criteria|standard|guideline|procedure|protocol|method|technique|approach|strategy|plan|design|model|template|pattern|framework|architecture|infrastructure|foundation|base|core|engine|driver|handler|manager|controller|processor|generator|parser|formatter|validator|converter|transformer|adapter|connector|interface|gateway|proxy|bridge|wrapper|decorator|filter|interceptor|middleware|plugin|extension|addon|module|library|package|bundle|suite|toolkit|framework|platform|environment|context|scope|domain|namespace|workspace|project|solution|application|program|software|tool|utility|service|daemon|agent|client|server|host|node|endpoint|resource|asset|entity|object|instance|element|item|unit|piece|part|component|segment|section|block|chunk|fragment|portion|share|slice|subset|collection|set|list|array|queue|stack|tree|graph|network|cluster|group|batch|bundle|package|container|wrapper|envelope|header|footer|body|content|payload|data|information|knowledge|intelligence|insight|analysis|report|summary|statistics|metrics|measurement|indicator|signal|flag|marker|tag|label|annotation|comment|note|remark|observation|finding|result|outcome|output|product|artifact|deliverable|milestone|achievement|goal|objective|target|aim|purpose|intention|plan|strategy|approach|method|technique|procedure|process|workflow|pipeline|chain|sequence|series|cycle|loop|iteration|round|turn|step|stage|phase|level|tier|layer\w*)\b'
        ]
        
        for pattern in action_patterns + object_patterns:
            matches = re.findall(pattern, combined_text, re.IGNORECASE)
            testable_entities.extend([match.lower() for match in matches if len(match) > 2])
        
        # Remove duplicates and return most frequent
        entity_counts = Counter(testable_entities)
        return [entity for entity, count in entity_counts.most_common(20)]
    
    def generate_universal_test_scenarios(self, domain, entities, context):
        """Generate test scenarios that work for any domain"""
        scenarios = []
        
        # Universal test patterns that work across domains
        universal_patterns = [
            "Create {entity} with valid data",
            "Retrieve {entity} with valid identifier", 
            "Update {entity} with modified data",
            "Delete {entity} with confirmation",
            "Validate {entity} data format",
            "Handle {entity} error conditions",
            "Test {entity} security access",
            "Verify {entity} business rules",
            "Check {entity} integration points",
            "Monitor {entity} performance"
        ]
        
        # Generate scenarios for top entities
        for entity in entities[:5]:  # Top 5 entities
            for pattern in universal_patterns[:6]:  # Top 6 patterns
                scenario = pattern.format(entity=entity)
                scenarios.append({
                    'scenario': scenario,
                    'entity': entity,
                    'pattern': pattern,
                    'domain': domain
                })
        
        return scenarios
    
    def adapt_validation_criteria(self, domain, context_terms):
        """Adapt validation criteria based on detected domain"""
        
        # Base criteria that apply to all domains
        base_criteria = ['data', 'system', 'user', 'process', 'validation', 'error', 'security']
        
        # Domain-specific critical terms
        domain_criteria = {
            'financial': ['account', 'transaction', 'payment', 'authentication', 'authorization'],
            'healthcare': ['patient', 'medical', 'clinical', 'privacy', 'compliance'],
            'ecommerce': ['product', 'order', 'customer', 'inventory', 'checkout'],
            'technology': ['api', 'service', 'integration', 'performance', 'monitoring'],
            'manufacturing': ['production', 'quality', 'equipment', 'safety', 'process'],
            'education': ['student', 'course', 'learning', 'assessment', 'progress'],
            'government': ['citizen', 'service', 'compliance', 'regulation', 'access'],
            'transportation': ['vehicle', 'route', 'tracking', 'delivery', 'logistics']
        }
        
        # Combine base + domain-specific + context terms
        expected_terms = base_criteria.copy()
        if domain in domain_criteria:
            expected_terms.extend(domain_criteria[domain])
        
        # Add context terms that match domain
        relevant_context_terms = [term for term in context_terms if len(term) > 3 and ' ' not in term]
        expected_terms.extend(relevant_context_terms[:10])
        
        return list(set(expected_terms))  # Remove duplicates

# Global adapter instance
universal_adapter = UniversalDomainAdapter()