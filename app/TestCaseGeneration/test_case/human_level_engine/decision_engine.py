"""
Decision Engine - Makes 14 key decisions like humans do

Replicates MICRO-STEP 9-14: Decision-making process
"""

from typing import Dict, Tuple, List
from dataclasses import dataclass


@dataclass
class Decisions:
    """Container for all test case decisions"""
    include_login: Tuple[bool, str]
    detail_level: Tuple[str, str]
    field_list: Tuple[List[str], str]
    naming_convention: Tuple[str, str]
    test_languages: Tuple[List[str], str]
    test_browsers: Tuple[List[str], str]
    test_password_masking: Tuple[bool, str]
    expected_result_detail: Tuple[str, str]
    include_negative_tests: Tuple[bool, str]
    test_button_functionality: Tuple[bool, str]
    handle_missing_fields: Tuple[str, str]
    test_account_type: Tuple[str, str]
    test_data_type: Tuple[str, str]
    priority: Tuple[str, str]


class DecisionEngine:
    """Makes all 14 decisions for test case generation"""
    
    def make_all_decisions(self, feature, context: Dict) -> Decisions:
        """Make all 14 decisions for a feature"""
        
        return Decisions(
            include_login=self.decide_include_login(feature),
            detail_level=self.decide_detail_level(feature),
            field_list=self.decide_field_list(feature, context),
            naming_convention=self.decide_naming_convention(feature, context),
            test_languages=self.decide_test_languages(context),
            test_browsers=self.decide_test_browsers(context),
            test_password_masking=self.decide_test_password_masking(feature),
            expected_result_detail=self.decide_expected_result_detail(),
            include_negative_tests=self.decide_include_negative_tests(feature),
            test_button_functionality=self.decide_test_button_functionality(feature),
            handle_missing_fields=self.decide_handle_missing_fields(),
            test_account_type=self.decide_test_account_type(context),
            test_data_type=self.decide_test_data_type(),
            priority=self.decide_priority(feature, context)
        )
    
    def decide_include_login(self, feature) -> Tuple[bool, str]:
        """DECISION 1: Should test case include login steps?"""
        # Always include for independence
        return True, "Include for test independence"
    
    def decide_detail_level(self, feature) -> Tuple[str, str]:
        """DECISION 2: What level of detail for steps?"""
        return "medium", "Clear but flexible - no hardcoded data"
    
    def decide_field_list(self, feature, context: Dict) -> Tuple[List[str], str]:
        """DECISION 3: Which fields to validate?"""
        fields = feature.fields.copy() if hasattr(feature, 'fields') else []
        
        # Add domain knowledge
        domain = context.get('domain', 'Generic')
        if domain == 'BSS' and 'profile' in feature.location.lower():
            domain_fields = ['Billing address', 'Contact type', 'Billing Type', 'Billing language', 'Nick name']
            fields.extend(f for f in domain_fields if f not in fields)
        
        return fields, "HLD fields + Domain knowledge"
    
    def decide_naming_convention(self, feature, context: Dict) -> Tuple[str, str]:
        """DECISION 4: How to name test case?"""
        convention = "TC<ID>_<Feature>_<Language>_<Browser>"
        return convention, "Self-documenting with full context"
    
    def decide_test_languages(self, context: Dict) -> Tuple[List[str], str]:
        """DECISION 5: Which languages to test?"""
        languages = context.get('languages', ['EN'])
        if len(languages) > 1:
            return languages, "Bilingual requirement - test both"
        return languages, "Single language system"
    
    def decide_test_browsers(self, context: Dict) -> Tuple[List[str], str]:
        """DECISION 6: Which browsers to test?"""
        browsers = context.get('browsers', ['Chrome', 'Edge', 'Firefox'])
        return browsers, "Cover 95% user base"
    
    def decide_test_password_masking(self, feature) -> Tuple[bool, str]:
        """DECISION 7: Test password masking?"""
        if 'password' in feature.name.lower() or any('password' in f.lower() for f in feature.fields):
            return True, "Security requirement - passwords must be masked"
        return False, "No password field present"
    
    def decide_expected_result_detail(self) -> Tuple[str, str]:
        """DECISION 8: How detailed should expected results be?"""
        return "specific", "Use specific page names for verification"
    
    def decide_include_negative_tests(self, feature) -> Tuple[bool, str]:
        """DECISION 9: Include negative test cases?"""
        if feature.action_type in ['UPDATE', 'CREATE']:
            return True, "Test error handling for input operations"
        return False, "View-only operation - positive tests sufficient"
    
    def decide_test_button_functionality(self, feature) -> Tuple[bool, str]:
        """DECISION 10: Test button functionality?"""
        if feature.ui_elements:
            return True, "Create separate test case for button functionality"
        return False, "No interactive elements"
    
    def decide_handle_missing_fields(self) -> Tuple[str, str]:
        """DECISION 11: How to handle missing fields?"""
        return "check_and_document", "Check HLD, clarify with BA, document finding"
    
    def decide_test_account_type(self, context: Dict) -> Tuple[str, str]:
        """DECISION 12: Which test account to use?"""
        domain = context.get('domain', 'Generic')
        if domain == 'BSS':
            return "Active_Consolidated", "Most common scenario with all features"
        return "Standard", "Standard test account"
    
    def decide_test_data_type(self) -> Tuple[str, str]:
        """DECISION 13: Real or fake data?"""
        return "realistic_fake", "Balance between realism and privacy"
    
    def decide_priority(self, feature, context: Dict) -> Tuple[str, str]:
        """DECISION 14: Test case priority?"""
        # Critical features
        critical_features = ['login', 'authentication', 'payment', 'checkout']
        if any(cf in feature.name.lower() for cf in critical_features):
            return "High", "Critical user journey"
        
        # High priority features
        high_features = ['profile', 'account', 'dashboard']
        if any(hf in feature.name.lower() for hf in high_features):
            return "High", "Core feature"
        
        return "Medium", "Standard feature"
