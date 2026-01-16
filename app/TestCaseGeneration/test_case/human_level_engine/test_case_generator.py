"""
Test Case Generator - Assembles test cases like humans do

Replicates MICRO-STEP 10-15: Test case formulation and assembly
"""

from typing import Dict, List
from dataclasses import dataclass, field


@dataclass
class TestCase:
    """Represents a complete test case"""
    id: str
    name: str
    language: str
    browser: str
    action_steps: List[str] = field(default_factory=list)
    expected_results: List[str] = field(default_factory=list)
    priority: str = "Medium"
    feature_name: str = ""
    fields_validated: List[str] = field(default_factory=list)


class TestCaseGenerator:
    """Generates complete test cases using human-like assembly"""
    
    def __init__(self, system_name: str = "Portal"):
        self.system_name = system_name
        self.tc_counter = 1
    
    def generate_test_case(self, feature, context: Dict, decisions) -> TestCase:
        """Generate a single test case"""
        
        # Create base test case
        tc = TestCase(
            id=f"TC{self.tc_counter:02d}",
            name=self._generate_name(feature, context),
            language=decisions.test_languages[0][0],  # First language
            browser=decisions.test_browsers[0][0],  # First browser
            priority=decisions.priority[0],
            feature_name=feature.name,
            fields_validated=decisions.field_list[0]
        )
        
        # Generate action steps
        tc.action_steps = self._generate_action_steps(feature, decisions)
        
        # Generate expected results
        tc.expected_results = self._generate_expected_results(tc.action_steps)
        
        self.tc_counter += 1
        return tc
    
    def generate_variations(self, base_tc: TestCase, languages: List[str], browsers: List[str]) -> List[TestCase]:
        """Generate cross-browser/language variations"""
        variations = []
        tc_id = int(base_tc.id.replace('TC', ''))
        
        for lang in languages:
            for browser in browsers:
                # Skip the base combination
                if lang == base_tc.language and browser == base_tc.browser:
                    continue
                
                # Create variation
                var_tc = TestCase(
                    id=f"TC{tc_id:02d}",
                    name=self._update_name_for_variation(base_tc.name, lang, browser),
                    language=lang,
                    browser=browser,
                    action_steps=base_tc.action_steps.copy(),
                    expected_results=base_tc.expected_results.copy(),
                    priority=base_tc.priority,
                    feature_name=base_tc.feature_name,
                    fields_validated=base_tc.fields_validated.copy()
                )
                variations.append(var_tc)
                tc_id += 1
        
        return variations
    
    def _generate_name(self, feature, context: Dict) -> str:
        """Generate test case name following convention"""
        # Format: TC<ID>_<Feature>_<Language>_<Browser>
        lang = context.get('languages', ['EN'])[0]
        browser = context.get('browsers', ['Chrome'])[0]
        
        return f"TC{self.tc_counter:02d}_{feature.name}_{lang}_{browser}"
    
    def _generate_action_steps(self, feature, decisions) -> List[str]:
        """Generate action steps following human pattern"""
        steps = []
        
        # STEP 1-4: Login flow (if needed)
        if decisions.include_login[0]:
            steps.extend(self._get_login_steps())
        
        # STEP 5: Navigate and validate
        if feature.action_type == 'VIEW':
            steps.append(self._get_validation_step(feature, decisions.field_list[0]))
        elif feature.action_type == 'UPDATE':
            steps.append(self._get_update_step(feature))
        elif feature.action_type == 'TOGGLE':
            steps.append(self._get_toggle_step(feature))
        
        return steps
    
    def _get_login_steps(self) -> List[str]:
        """Get standard login steps"""
        return [
            f"Launch {self.system_name} portal url",
            "Click Sign in",
            "Enter username and click continue",
            "Enter password and click Sign in"
        ]
    
    def _get_validation_step(self, feature, fields: List[str]) -> str:
        """Get validation step with specific fields"""
        if fields:
            field_list = ", ".join(fields)
            return f"Validate {field_list} in {feature.location}"
        return f"Validate {feature.location} displays correctly"
    
    def _get_update_step(self, feature) -> str:
        """Get update step"""
        return f"Update fields in {feature.location} and save changes"
    
    def _get_toggle_step(self, feature) -> str:
        """Get toggle step"""
        return f"Toggle setting in {feature.location} and verify state"
    
    def _generate_expected_results(self, action_steps: List[str]) -> List[str]:
        """Generate expected results matching action steps 1:1"""
        results = []
        
        for step in action_steps:
            if "Launch" in step:
                results.append(f"{self.system_name} portal launched Successfully")
            elif "Click Sign in" in step:
                results.append(f"{self.system_name} Sign in page displayed Successfully")
            elif "Enter username" in step:
                results.append("Password page displayed Successfully")
            elif "Enter password" in step:
                results.append(f"{self.system_name} dashboard opened Successfully")
            elif "Validate" in step:
                # Extract what's being validated
                validated_item = step.split("Validate ")[1] if "Validate " in step else "fields"
                results.append(f"Successfully validated the {validated_item}")
            elif "Update" in step:
                results.append("Changes saved successfully")
            elif "Toggle" in step:
                results.append("Setting toggled and state persisted")
            else:
                results.append("Action completed successfully")
        
        return results
    
    def _update_name_for_variation(self, base_name: str, lang: str, browser: str) -> str:
        """Update test case name for variation"""
        # Replace language and browser in name
        parts = base_name.split('_')
        if len(parts) >= 4:
            parts[-2] = lang
            parts[-1] = browser
            return '_'.join(parts)
        return base_name
    
    def format_for_excel(self, test_cases: List[TestCase]) -> List[Dict]:
        """Format test cases for Excel output"""
        excel_data = []
        
        for tc in test_cases:
            excel_data.append({
                'Test Case Name': tc.name,
                'Action': '\n'.join(f"{i+1}. {step}" for i, step in enumerate(tc.action_steps)),
                'Expected Result': '\n'.join(f"{i+1}. {result}" for i, result in enumerate(tc.expected_results)),
                'Priority': tc.priority
            })
        
        return excel_data
