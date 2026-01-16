# INTEGRATION DIAGRAM: How It Works for ANY File

## FLOW DIAGRAM

```
┌─────────────────────────────────────────────────────────────────┐
│                     API REQUEST                                  │
│  POST /generate/test_case_gen                                   │
│  Body: { azure_url, context, version_type, ... }               │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                  DOWNLOAD FILE                                   │
│  Azure Blob Storage → Local File                                │
│  Supports: PDF, Excel, Word, Text                               │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              EXTRACT TEXT (ANY FILE TYPE)                        │
│  ┌──────────┬──────────┬──────────┬──────────┐                 │
│  │   PDF    │  Excel   │   Word   │   Text   │                 │
│  │ PyPDF2   │ Pandas   │  docx    │  open()  │                 │
│  └────┬─────┴────┬─────┴────┬─────┴────┬─────┘                 │
│       └──────────┴──────────┴──────────┘                        │
│                    │                                             │
│              Plain Text String                                   │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              DECISION: USE HUMAN ENGINE?                         │
│  config['use_human_engine'] = True/False                        │
│  version_type in ['hld', 'sit']?                                │
└────────────┬────────────────────────────────┬───────────────────┘
             │ YES                            │ NO
             ▼                                ▼
┌──────────────────────────────┐  ┌──────────────────────────────┐
│   HUMAN-LEVEL ENGINE         │  │   EXISTING LLM FLOW          │
│                              │  │   (Fallback)                 │
│  ┌────────────────────────┐ │  │                              │
│  │ 1. Context Extractor   │ │  │  Use existing prompts        │
│  │    - System name       │ │  │  and LLM calls               │
│  │    - Domain (BSS/etc)  │ │  │                              │
│  │    - Languages         │ │  │                              │
│  │    - Browsers          │ │  │                              │
│  └────────┬───────────────┘ │  │                              │
│           ▼                  │  │                              │
│  ┌────────────────────────┐ │  │                              │
│  │ 2. Feature Extractor   │ │  │                              │
│  │    - Parse sentences   │ │  │                              │
│  │    - Extract features  │ │  │                              │
│  │    - Word-by-word      │ │  │                              │
│  └────────┬───────────────┘ │  │                              │
│           ▼                  │  │                              │
│  ┌────────────────────────┐ │  │                              │
│  │ 3. Decision Engine     │ │  │                              │
│  │    - 14 decisions      │ │  │                              │
│  │    - Per feature       │ │  │                              │
│  └────────┬───────────────┘ │  │                              │
│           ▼                  │  │                              │
│  ┌────────────────────────┐ │  │                              │
│  │ 4. Test Case Generator │ │  │                              │
│  │    - Assemble cases    │ │  │                              │
│  │    - Create variations │ │  │                              │
│  └────────┬───────────────┘ │  │                              │
│           ▼                  │  │                              │
│  ┌────────────────────────┐ │  │                              │
│  │ 5. Quality Validator   │ │  │                              │
│  │    - 7 criteria        │ │  │                              │
│  │    - Quality score     │ │  │                              │
│  └────────┬───────────────┘ │  │                              │
└───────────┼──────────────────┘  └──────────────┬───────────────┘
            │                                     │
            ▼                                     │
┌──────────────────────────────┐                 │
│  QUALITY CHECK               │                 │
│  Score >= 70%?               │                 │
└────┬─────────────────┬───────┘                 │
     │ YES             │ NO                      │
     │                 ▼                         │
     │    ┌──────────────────────────┐          │
     │    │  LLM FALLBACK/ENHANCE    │          │
     │    │  Use LLM to improve      │          │
     │    └──────────┬───────────────┘          │
     │               │                           │
     └───────────────┴───────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                  FORMAT OUTPUT                                   │
│  Convert to Excel format:                                        │
│  - Test Case Name                                                │
│  - Action (numbered steps)                                       │
│  - Expected Result (numbered)                                    │
│  - Priority                                                      │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                  JSON RESPONSE                                   │
│  {                                                               │
│    "test_case_generation": [...],                               │
│    "quality_score": 92.5,                                       │
│    "generation_method": "human_level_engine",                   │
│    "processing_info": {...}                                     │
│  }                                                               │
└─────────────────────────────────────────────────────────────────┘
```

---

## FILE TYPE HANDLING

```
ANY FILE TYPE
    │
    ├─ PDF (.pdf)
    │   └─ PyPDF2.PdfReader → Extract text from all pages
    │
    ├─ Excel (.xlsx, .xls)
    │   └─ pandas.read_excel → Convert cells to text
    │
    ├─ Word (.docx, .doc)
    │   └─ docx.Document → Extract paragraphs
    │
    └─ Text (.txt, .md)
        └─ open() → Read directly
    
    ↓
    
PLAIN TEXT STRING
    │
    └─ Feed to Human-Level Pipeline
        (No file-specific logic needed!)
```

---

## DOMAIN AUTO-DETECTION

```
TEXT INPUT (from any file)
    │
    ▼
KEYWORD ANALYSIS
    │
    ├─ Contains: billing, account, invoice, payment?
    │   └─ Domain = BSS
    │
    ├─ Contains: cart, checkout, product, order?
    │   └─ Domain = E-commerce
    │
    ├─ Contains: transfer, transaction, balance, loan?
    │   └─ Domain = Banking
    │
    └─ Contains: patient, appointment, medical?
        └─ Domain = Healthcare
    
    ↓
    
LOAD DOMAIN KNOWLEDGE
    │
    └─ BSS: Profile fields = [Billing address, Contact type, ...]
    └─ E-commerce: Cart fields = [Product name, Quantity, ...]
    └─ Banking: Account fields = [Account number, Balance, ...]
```

---

## CONFIGURATION FLOW

```
API Request
    │
    ▼
Load Config
    │
    ├─ use_human_engine: True/False
    ├─ quality_threshold: 70
    ├─ fallback_to_llm: True/False
    ├─ domain: 'auto' or specific
    └─ enable_cross_browser: True/False
    
    ↓
    
Apply Config
    │
    ├─ IF use_human_engine = True
    │   └─ Run Human-Level Pipeline
    │
    ├─ IF quality < threshold AND fallback_to_llm = True
    │   └─ Use LLM Enhancement
    │
    └─ IF use_human_engine = False
        └─ Use Existing LLM Flow
```

---

## QUALITY ASSURANCE FLOW

```
Test Cases Generated
    │
    ▼
Validate Each Test Case
    │
    ├─ Specificity? (Exact fields named)
    ├─ Actionability? (Clear steps)
    ├─ Completeness? (Setup + Action + Validation)
    ├─ Traceability? (Descriptive name)
    ├─ Independence? (Standalone)
    ├─ Repeatability? (Consistent)
    └─ Verifiability? (Specific results)
    
    ↓
    
Calculate Score
    │
    └─ (Passed Criteria / 7) × 100 = Quality Score
    
    ↓
    
Decision
    │
    ├─ Score >= 70%? → Return Results
    └─ Score < 70%? → LLM Fallback
```

---

## EXAMPLE: BSS-S HLD (PDF)

```
1. API Request
   POST /generate/test_case_gen
   Body: { azure_url: "hld.pdf", version_type: "hld" }

2. Download PDF
   Azure Blob → /tmp/hld.pdf

3. Extract Text
   PyPDF2 → "High Level Design for BSS-S... profile TAB user should..."

4. Run Human Engine
   Context: { system: "BSS-S", domain: "BSS", languages: ["EN", "FR"] }
   Features: [Validate Profile Tab, Update Password, ...]
   Decisions: 14 decisions × 2 features = 28 decisions
   Test Cases: 2 features × 2 languages × 5 browsers = 20 test cases

5. Validate Quality
   Specificity: 100%, Actionability: 95%, ... → Score: 92.5%

6. Return Response
   {
     "test_case_generation": [20 test cases],
     "quality_score": 92.5,
     "generation_method": "human_level_engine"
   }
```

---

## EXAMPLE: E-commerce HLD (Word)

```
1. API Request
   POST /generate/test_case_gen
   Body: { azure_url: "ecommerce.docx", version_type: "hld" }

2. Download Word
   Azure Blob → /tmp/ecommerce.docx

3. Extract Text
   docx.Document → "User can add products to cart... checkout process..."

4. Run Human Engine
   Context: { system: "E-commerce", domain: "E-commerce", languages: ["EN"] }
   Features: [Add to Cart, Checkout, View Orders, ...]
   Decisions: 14 decisions × 3 features = 42 decisions
   Test Cases: 3 features × 1 language × 3 browsers = 9 test cases

5. Validate Quality
   Score: 88.5%

6. Return Response
   {
     "test_case_generation": [9 test cases],
     "quality_score": 88.5,
     "generation_method": "human_level_engine"
   }
```

---

## EXAMPLE: User Stories (Excel)

```
1. API Request
   POST /generate/test_case_gen
   Body: { azure_url: "stories.xlsx", version_type: "user_story" }

2. Download Excel
   Azure Blob → /tmp/stories.xlsx

3. Extract Text
   pandas → "User Story 1: As a customer, I want to login..."

4. Run Human Engine
   Context: { system: "Portal", domain: "Generic", languages: ["EN"] }
   Features: [Login, Register, Reset Password, ...]
   Decisions: 14 decisions × 3 features = 42 decisions
   Test Cases: 3 features × 1 language × 2 browsers = 6 test cases

5. Validate Quality
   Score: 75.0%

6. Return Response
   {
     "test_case_generation": [6 test cases],
     "quality_score": 75.0,
     "generation_method": "human_level_engine"
   }
```

---

## KEY POINTS

### ✅ Works for ANY File
- Text extraction handles all file types
- No hardcoded file assumptions
- Pattern-based feature extraction

### ✅ Auto-Detects Everything
- Domain (BSS, E-commerce, Banking, etc.)
- System name
- Languages (EN, FR, ES, etc.)
- Browsers (Chrome, Edge, Firefox, etc.)

### ✅ Configurable
- Enable/disable human engine
- Set quality threshold
- Enable/disable fallback
- Control variations

### ✅ Quality Assured
- 7 validation criteria
- Automatic quality scoring
- LLM fallback for low quality

### ✅ No Changes to Existing Flow
- Add as optional enhancement
- Keep existing LLM flow as fallback
- Gradual rollout possible

**READY TO INTEGRATE - WORKS FOR ANY FILE!** 🎯
