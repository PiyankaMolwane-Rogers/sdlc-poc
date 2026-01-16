# Human-Level Test Case Generation Engine

## Overview
This module replicates the complete cognitive process of expert QA engineers to generate high-quality, actionable test cases from any HLD document.

## Architecture

```
HLD Document
    ↓
[ContextExtractor] → Extract system info, domain, languages, browsers
    ↓
[FeatureExtractor] → Parse features word-by-word like humans
    ↓
[DecisionEngine] → Make 14 key decisions per feature
    ↓
[TestCaseGenerator] → Assemble test cases with human structure
    ↓
[QualityValidator] → Validate against 7 quality criteria
    ↓
High-Quality Test Cases
```

## Modules

### 1. `context_extractor.py`
**Purpose:** Extract context from HLD (MICRO-STEP 1-4)

**Extracts:**
- System name
- Domain (BSS, E-commerce, Banking, etc.)
- User types
- Supported languages
- Supported browsers
- Features mentioned

**Example:**
```python
from context_extractor import ContextExtractor

extractor = ContextExtractor()
context = extractor.extract(hld_text)
# Returns: {'system_name': 'MyBusinessHub', 'domain': 'BSS', ...}
```

---

### 2. `feature_extractor.py`
**Purpose:** Extract features from HLD (MICRO-STEP 5-8)

**Process:**
- Splits HLD into sentences
- Identifies feature sentences
- Parses word-by-word
- Extracts: location, action type, fields, UI elements
- Adds domain knowledge

**Example:**
```python
from feature_extractor import FeatureExtractor

extractor = FeatureExtractor(domain='BSS')
features = extractor.extract_features(hld_text)
# Returns: [Feature(name='Validate Profile tab', action_type='VIEW', ...)]
```

---

### 3. `decision_engine.py`
**Purpose:** Make 14 key decisions (MICRO-STEP 9-14)

**14 Decisions:**
1. Include login steps?
2. Detail level?
3. Which fields to validate?
4. Naming convention?
5. Test languages?
6. Test browsers?
7. Test password masking?
8. Expected result detail?
9. Include negative tests?
10. Test button functionality?
11. Handle missing fields?
12. Test account type?
13. Test data type?
14. Priority?

**Example:**
```python
from decision_engine import DecisionEngine

engine = DecisionEngine()
decisions = engine.make_all_decisions(feature, context)
# Returns: Decisions object with all 14 decisions + reasoning
```

---

### 4. `test_case_generator.py`
**Purpose:** Assemble test cases (MICRO-STEP 10-15)

**Generates:**
- Test case name (TC<ID>_<Feature>_<Lang>_<Browser>)
- Action steps (numbered, clear)
- Expected results (1:1 mapping)
- Cross-browser/language variations

**Example:**
```python
from test_case_generator import TestCaseGenerator

generator = TestCaseGenerator(system_name='MyBusinessHub')
tc = generator.generate_test_case(feature, context, decisions)
# Returns: TestCase with complete structure
```

---

### 5. `quality_validator.py`
**Purpose:** Validate against 7 criteria (MICRO-STEP 11)

**7 Quality Criteria:**
1. **Specificity** - Exact fields named
2. **Actionability** - Clear, executable steps
3. **Completeness** - Setup + Action + Validation
4. **Traceability** - Descriptive naming
5. **Independence** - Runs standalone
6. **Repeatability** - Consistent results
7. **Verifiability** - Specific expected results

**Example:**
```python
from quality_validator import QualityValidator

validator = QualityValidator()
score, results = validator.validate_all(test_case)
# Returns: (90.0, {'specificity': (True, 'Specific fields listed'), ...})
```

---

### 6. `pipeline.py`
**Purpose:** Main orchestrator connecting all components

**Complete Process:**
1. Extract context
2. Extract features
3. Make decisions
4. Generate test cases
5. Create variations
6. Validate quality
7. Format output

**Example:**
```python
from pipeline import HumanLevelPipeline

pipeline = HumanLevelPipeline()
results = pipeline.generate_test_cases(hld_text)

# Returns:
# {
#     'test_cases': [...],
#     'excel_data': [...],
#     'context': {...},
#     'quality_report': {...},
#     'summary': {...}
# }
```

---

## Usage

### Basic Usage
```python
from app.TestCaseGeneration.test_case.human_level_engine import HumanLevelPipeline

# Initialize pipeline
pipeline = HumanLevelPipeline()

# Generate from text
results = pipeline.generate_test_cases(hld_text)

# Or generate from file
results = pipeline.generate_from_file('path/to/hld.txt')

# Access results
test_cases = results['test_cases']
quality_score = results['summary']['average_quality_score']
excel_data = results['excel_data']
```

### Integration with Existing Code
```python
# In views.py
from app.TestCaseGeneration.test_case.human_level_engine import HumanLevelPipeline

def test_case_generation_view(...):
    # Extract HLD text
    hld_text = extract_text_from_file(file_path)
    
    # Run human-level pipeline
    pipeline = HumanLevelPipeline()
    results = pipeline.generate_test_cases(hld_text)
    
    # Format for API response
    return json_response(True, 200, {
        'test_case_generation': results['excel_data'],
        'quality_score': results['summary']['average_quality_score']
    })
```

---

## Output Format

### Test Case Structure
```python
TestCase(
    id='TC01',
    name='TC01_Validate Profile tab_EN_Chrome',
    language='EN',
    browser='Chrome',
    action_steps=[
        'Launch MyBusinessHub portal url',
        'Click Sign in',
        'Enter username and click continue',
        'Enter password and click Sign in',
        'Validate Billing address, Contact type, Billing Type, Billing language and Nick name in Profile tab'
    ],
    expected_results=[
        'MyBusinessHub portal launched Successfully',
        'MyBusinessHub Sign in page displayed Successfully',
        'Password page displayed Successfully',
        'MyBusinessHub dashboard opened Successfully',
        'Successfully validated the Billing address, Contact type, Billing Type, Billing language and Nick name in Profile tab'
    ],
    priority='High',
    fields_validated=['Billing address', 'Contact type', 'Billing Type', 'Billing language', 'Nick name']
)
```

### Excel Format
```python
{
    'Test Case Name': 'TC01_Validate Profile tab_EN_Chrome',
    'Action': '1. Launch MyBusinessHub portal url\n2. Click Sign in\n3. Enter username and click continue\n4. Enter password and click Sign in\n5. Validate Billing address, Contact type, Billing Type, Billing language and Nick name in Profile tab',
    'Expected Result': '1. MyBusinessHub portal launched Successfully\n2. MyBusinessHub Sign in page displayed Successfully\n3. Password page displayed Successfully\n4. MyBusinessHub dashboard opened Successfully\n5. Successfully validated the Billing address, Contact type, Billing Type, Billing language and Nick name in Profile tab',
    'Priority': 'High'
}
```

---

## Quality Metrics

### Target Metrics
- **Quality Score:** 90%+
- **Specificity:** 100% (exact field names)
- **Actionability:** 100% (clear steps)
- **Completeness:** 100% (setup + action + validation)
- **Traceability:** 100% (descriptive names)
- **Independence:** 100% (standalone execution)
- **Repeatability:** 100% (consistent results)
- **Verifiability:** 100% (specific expected results)

---

## Extension Points

### Adding New Domains
```python
# In context_extractor.py
self.domain_keywords['Healthcare'] = ['patient', 'appointment', 'medical']

# In feature_extractor.py
domain_fields['Healthcare'] = {
    'profile': ['Patient ID', 'Name', 'DOB', 'Insurance'],
    'appointment': ['Date', 'Time', 'Doctor', 'Reason']
}
```

### Adding New Decision Rules
```python
# In decision_engine.py
def decide_new_criterion(self, feature, context) -> Tuple[bool, str]:
    """DECISION 15: New decision logic"""
    # Your logic here
    return True, "Reasoning"
```

### Custom Quality Criteria
```python
# In quality_validator.py
def validate_custom_criterion(self, tc) -> Tuple[bool, str]:
    """CRITERION 8: Custom validation"""
    # Your validation logic
    return True, "Validation message"
```

---

## Testing

### Run Pipeline Test
```bash
cd app/TestCaseGeneration/test_case/human_level_engine
python pipeline.py
```

### Expected Output
```
================================================================================
HUMAN-LEVEL TEST CASE GENERATION PIPELINE
================================================================================

[PHASE 1] Extracting context from HLD...
  ✓ System: BSS-S
  ✓ Domain: BSS
  ✓ Languages: ['EN', 'FR']
  ✓ Browsers: ['Chrome', 'Edge', 'Firefox', 'iPhone', 'Android']
  ✓ Features found: 3

[PHASE 2] Extracting features...
  ✓ Extracted 2 features
    1. Validate Profile Tab (VIEW)
    2. Update Password (UPDATE)

[PHASE 3] Generating test cases...
  ✓ Generated 20 test cases

[PHASE 4] Validating quality...
  ✓ Average quality score: 92.5%
  ✓ Criteria pass rates:
    - specificity: 100%
    - actionability: 95%
    - completeness: 100%
    - traceability: 100%
    - independence: 100%
    - repeatability: 85%
    - verifiability: 90%

[PHASE 5] Formatting output...
  ✓ Formatted 20 test cases for Excel

================================================================================
GENERATION COMPLETE
================================================================================
```

---

## Status

**Current Status:** ✅ Code structure designed and implemented

**Next Steps:**
1. Test with real HLD documents
2. Refine domain field mappings
3. Add more decision rules
4. Integrate with existing views.py
5. Add prompt-based fallback for complex scenarios

---

## Files Created

```
human_level_engine/
├── __init__.py                 # Module initialization
├── context_extractor.py        # Context extraction (MICRO-STEP 1-4)
├── feature_extractor.py        # Feature extraction (MICRO-STEP 5-8)
├── decision_engine.py          # Decision making (MICRO-STEP 9-14)
├── test_case_generator.py      # Test case assembly (MICRO-STEP 10-15)
├── quality_validator.py        # Quality validation (MICRO-STEP 11)
├── pipeline.py                 # Main orchestrator
└── README.md                   # This file
```

**Total Lines of Code:** ~1,500 lines
**Modules:** 6 core modules + 1 orchestrator
**Quality Criteria:** 7 validation rules
**Decisions:** 14 decision points
**Domains Supported:** BSS, E-commerce (extensible)

---

## License
Internal use only - Part of MGMT AI SDLC project
