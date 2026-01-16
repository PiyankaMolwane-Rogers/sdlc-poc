"""
Human-Level Test Case Generation Pipeline

Main orchestrator that connects all components to replicate
the complete human cognitive process for test case generation.
"""

from typing import Dict, List
from .context_extractor import ContextExtractor
from .feature_extractor import FeatureExtractor
from .decision_engine import DecisionEngine
from .test_case_generator import TestCaseGenerator
from .quality_validator import QualityValidator
from .no_hallucination_extractor import NoHallucinationExtractor


class HumanLevelPipeline:
    """
    Complete pipeline that replicates human QA engineer process
    
    Process Flow:
    1. Extract context from HLD
    2. Extract features
    3. Make decisions for each feature
    4. Generate test cases
    5. Create variations (cross-browser/language)
    6. Validate quality
    """
    
    def __init__(self):
        self.context_extractor = ContextExtractor()
        self.decision_engine = DecisionEngine()
        self.quality_validator = QualityValidator()
        self.no_hallucination_extractor = NoHallucinationExtractor()
    
    def generate_test_cases(self, hld_text: str, context: str = "") -> Dict:
        """
        Generate human-level test cases from HLD
        
        Args:
            hld_text: Complete HLD document text
        
        Returns:
            {
                'test_cases': List of test cases,
                'context': Extracted context,
                'quality_report': Quality validation results,
                'summary': Generation summary
            }
        """
        print("\n" + "="*80)
        print("HUMAN-LEVEL TEST CASE GENERATION PIPELINE")
        print("="*80)
        
        # PHASE 1: Extract Context (MICRO-STEP 1-4)
        print("\n[PHASE 1] Extracting context from HLD...")
        context = self.context_extractor.extract(hld_text)
        print(f"  ✓ System: {context['system_name']}")
        print(f"  ✓ Domain: {context['domain']}")
        print(f"  ✓ Languages: {context['languages']}")
        print(f"  ✓ Browsers: {context['browsers']}")
        print(f"  ✓ Features found: {len(context['features'])}")
        
        # PHASE 2: Extract Features (MICRO-STEP 5-8)
        print("\n[PHASE 2] Extracting features...")
        feature_extractor = FeatureExtractor(domain=context['domain'])
        features = feature_extractor.extract_features(hld_text)
        print(f"  ✓ Extracted {len(features)} features")
        for i, feature in enumerate(features[:5], 1):
            print(f"    {i}. {feature.name} ({feature.action_type})")
        if len(features) > 5:
            print(f"    ... and {len(features)-5} more")
        
        # PHASE 3: Generate Test Cases (MICRO-STEP 9-15)
        print("\n[PHASE 3] Generating test cases...")
        test_case_generator = TestCaseGenerator(system_name=context['system_name'])
        all_test_cases = []
        
        for feature in features:
            # Make decisions for this feature
            decisions = self.decision_engine.make_all_decisions(feature, context)
            
            # Generate base test case
            base_tc = test_case_generator.generate_test_case(feature, context, decisions)
            all_test_cases.append(base_tc)
            
            # Generate variations (cross-browser/language)
            if len(decisions.test_languages[0]) > 1 or len(decisions.test_browsers[0]) > 1:
                variations = test_case_generator.generate_variations(
                    base_tc,
                    decisions.test_languages[0],
                    decisions.test_browsers[0]
                )
                all_test_cases.extend(variations)
        
        print(f"  ✓ Generated {len(all_test_cases)} test cases")
        
        # PHASE 4: Validate Quality (MICRO-STEP 11)
        print("\n[PHASE 4] Validating quality...")
        quality_report = self.quality_validator.generate_quality_report(all_test_cases)
        print(f"  ✓ Average quality score: {quality_report['average_score']:.1f}%")
        print(f"  ✓ Criteria pass rates:")
        for criterion, count in quality_report['passed_criteria'].items():
            pass_rate = (count / len(all_test_cases) * 100) if all_test_cases else 0
            print(f"    - {criterion}: {pass_rate:.0f}%")
        
        # PHASE 5: Format Output
        print("\n[PHASE 5] Formatting output...")
        excel_data = test_case_generator.format_for_excel(all_test_cases)
        print(f"  ✓ Formatted {len(excel_data)} test cases for Excel")
        
        print("\n" + "="*80)
        print("GENERATION COMPLETE")
        print("="*80)
        
        return {
            'test_cases': all_test_cases,
            'excel_data': excel_data,
            'context': context,
            'quality_report': quality_report,
            'summary': {
                'total_test_cases': len(all_test_cases),
                'features_covered': len(features),
                'average_quality_score': quality_report['average_score'],
                'languages': context['languages'],
                'browsers': context['browsers']
            }
        }
    
    def generate_from_file(self, file_path: str) -> Dict:
        """Generate test cases from HLD file"""
        with open(file_path, 'r', encoding='utf-8') as f:
            hld_text = f.read()
        
        return self.generate_test_cases(hld_text)


# Example usage
if __name__ == "__main__":
    # Example HLD text
    sample_hld = """
    High Level Design Document for BSS-S Uplift
    
    Business customer launches the BSS-S web portal on internet browser.
    User lands onto the BSS-S portal's Home page.
    User is presented with the Login, Registration options.
    
    In profile TAB user should be able to see Name, Password, Invoice arrival 
    notification with respective change button for Password, Invoice arrival notification.
    
    System supports English (EN) and French (FR) languages.
    Compatible with Chrome, Edge, Firefox, iPhone mobile, and Android Tablet.
    """
    
    # Run pipeline
    pipeline = HumanLevelPipeline()
    results = pipeline.generate_test_cases(sample_hld)
    
    # Print summary
    print("\n" + "="*80)
    print("RESULTS SUMMARY")
    print("="*80)
    print(f"Total Test Cases: {results['summary']['total_test_cases']}")
    print(f"Features Covered: {results['summary']['features_covered']}")
    print(f"Quality Score: {results['summary']['average_quality_score']:.1f}%")
    print(f"Languages: {', '.join(results['summary']['languages'])}")
    print(f"Browsers: {', '.join(results['summary']['browsers'])}")
