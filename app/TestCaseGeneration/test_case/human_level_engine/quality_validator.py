"""
Quality Validator - Validates test cases against 7 quality criteria

Replicates MICRO-STEP 11: Quality check process
"""

from typing import Dict, Tuple, List


class QualityValidator:
    """Validates test cases against 7 human quality criteria"""
    
    def validate_all(self, test_case) -> Tuple[float, Dict]:
        """
        Validate test case against all 7 criteria
        
        Returns:
            (score, detailed_results)
            score: 0-100
            detailed_results: Dict with pass/fail for each criterion
        """
        results = {}
        
        results['specificity'] = self.validate_specificity(test_case)
        results['actionability'] = self.validate_actionability(test_case)
        results['completeness'] = self.validate_completeness(test_case)
        results['traceability'] = self.validate_traceability(test_case)
        results['independence'] = self.validate_independence(test_case)
        results['repeatability'] = self.validate_repeatability(test_case)
        results['verifiability'] = self.validate_verifiability(test_case)
        
        # Calculate score
        passed = sum(1 for r in results.values() if r[0])
        score = (passed / 7) * 100
        
        return score, results
    
    def validate_specificity(self, tc) -> Tuple[bool, str]:
        """
        CRITERION 1: Is test case specific?
        
        ❌ Bad: "Test profile"
        ✅ Good: "Validate Billing address, Contact type in Profile tab"
        """
        # Check if fields are explicitly named
        if not tc.fields_validated:
            return False, "No specific fields mentioned"
        
        # Check for generic terms
        generic_terms = ['fields', 'data', 'information', 'content']
        description = ' '.join(tc.action_steps).lower()
        if any(term in description for term in generic_terms) and not tc.fields_validated:
            return False, "Uses generic terms without specifics"
        
        return True, f"Specific fields listed: {', '.join(tc.fields_validated[:3])}"
    
    def validate_actionability(self, tc) -> Tuple[bool, str]:
        """
        CRITERION 2: Can someone execute it without questions?
        
        ❌ Bad: "Check if it works"
        ✅ Good: "1. Click Sign in 2. Enter username 3. Click Continue"
        """
        # Check if steps are clear
        for step in tc.action_steps:
            if len(step) < 10:
                return False, f"Step too vague: {step}"
            
            # Check for unclear terms
            unclear_terms = ['check', 'verify', 'test', 'ensure']
            if any(term in step.lower() for term in unclear_terms) and len(step) < 20:
                return False, f"Unclear step: {step}"
        
        return True, "All steps are clear and actionable"
    
    def validate_completeness(self, tc) -> Tuple[bool, str]:
        """
        CRITERION 3: Does it include setup, action, validation?
        
        ❌ Bad: "Validate profile fields"
        ✅ Good: "1. Login 2. Navigate 3. Validate 4. Logout"
        """
        has_setup = any('launch' in step.lower() or 'login' in step.lower() 
                       for step in tc.action_steps)
        has_action = len(tc.action_steps) > 0
        has_validation = any('validate' in step.lower() or 'verify' in step.lower() 
                            for step in tc.action_steps)
        
        if not has_setup:
            return False, "Missing setup steps (login/launch)"
        if not has_action:
            return False, "No action steps"
        if not has_validation:
            return False, "No validation step"
        
        return True, "Has setup, action, and validation"
    
    def validate_traceability(self, tc) -> Tuple[bool, str]:
        """
        CRITERION 4: Can we link it back to requirements?
        
        ❌ Bad: "TC001"
        ✅ Good: "TC01_Validate Profile tab_EN_Chrome"
        """
        # Check naming convention
        name_parts = tc.name.split('_')
        
        if len(name_parts) < 3:
            return False, "Name doesn't follow convention TC<ID>_<Feature>_<Lang>_<Browser>"
        
        if not tc.name.startswith('TC'):
            return False, "Name doesn't start with TC"
        
        if not tc.feature_name:
            return False, "No feature name specified"
        
        return True, f"Traceable: {tc.feature_name}"
    
    def validate_independence(self, tc) -> Tuple[bool, str]:
        """
        CRITERION 5: Can it run alone without dependencies?
        
        ❌ Bad: "Continue from TC05"
        ✅ Good: "1. Launch portal 2. Login 3. Test feature"
        """
        # Check for dependency indicators
        dependency_terms = ['continue from', 'after tc', 'depends on', 'requires tc']
        
        all_text = ' '.join(tc.action_steps + tc.expected_results).lower()
        if any(term in all_text for term in dependency_terms):
            return False, "Has dependencies on other test cases"
        
        # Check if starts from beginning
        first_step = tc.action_steps[0].lower() if tc.action_steps else ""
        if not any(term in first_step for term in ['launch', 'open', 'start', 'navigate to']):
            return False, "Doesn't start from beginning"
        
        return True, "Independent - starts from portal launch"
    
    def validate_repeatability(self, tc) -> Tuple[bool, str]:
        """
        CRITERION 6: Can it be repeated with same results?
        
        ❌ Bad: "Use any account"
        ✅ Good: "Use Active, Consolidated test account"
        """
        # Check if test data is specified
        if not tc.fields_validated and 'validate' in ' '.join(tc.action_steps).lower():
            return False, "Validation step without specified fields"
        
        # Check for ambiguous terms
        ambiguous_terms = ['any', 'some', 'random', 'whatever']
        all_text = ' '.join(tc.action_steps).lower()
        if any(term in all_text for term in ambiguous_terms):
            return False, "Contains ambiguous terms"
        
        return True, "Repeatable with consistent results"
    
    def validate_verifiability(self, tc) -> Tuple[bool, str]:
        """
        CRITERION 7: Can results be verified?
        
        ❌ Bad: "System works"
        ✅ Good: "MBH dashboard opened Successfully"
        """
        # Check if expected results are specific
        for result in tc.expected_results:
            if len(result) < 15:
                return False, f"Expected result too vague: {result}"
            
            # Check for vague terms
            vague_terms = ['works', 'correct', 'proper', 'good']
            if any(term in result.lower() for term in vague_terms):
                return False, f"Vague expected result: {result}"
        
        # Check 1:1 mapping
        if len(tc.action_steps) != len(tc.expected_results):
            return False, f"Action steps ({len(tc.action_steps)}) don't match expected results ({len(tc.expected_results)})"
        
        return True, "Specific, verifiable expected results"
    
    def generate_quality_report(self, test_cases: List) -> Dict:
        """Generate quality report for all test cases"""
        report = {
            'total_cases': len(test_cases),
            'average_score': 0,
            'passed_criteria': {
                'specificity': 0,
                'actionability': 0,
                'completeness': 0,
                'traceability': 0,
                'independence': 0,
                'repeatability': 0,
                'verifiability': 0
            },
            'failed_cases': []
        }
        
        total_score = 0
        for tc in test_cases:
            score, results = self.validate_all(tc)
            total_score += score
            
            # Count passed criteria
            for criterion, (passed, _) in results.items():
                if passed:
                    report['passed_criteria'][criterion] += 1
            
            # Track failed cases
            if score < 100:
                report['failed_cases'].append({
                    'name': tc.name,
                    'score': score,
                    'failed_criteria': [k for k, (p, _) in results.items() if not p]
                })
        
        report['average_score'] = total_score / len(test_cases) if test_cases else 0
        
        return report
