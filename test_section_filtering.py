#!/usr/bin/env python3
"""
Test script to verify section filtering functionality
"""

import sys
import os

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from TestCaseGeneration.test_case.test_case_utils import filter_functional_sections

def test_section_filtering():
    """Test the section filtering functionality"""
    
    # Sample sections that would typically be extracted from an HLD document
    test_sections = [
        {
            'heading': 'Introduction',
            'paragraphs': ['This document provides an overview of the system architecture and design.']
        },
        {
            'heading': 'Requirements Summary', 
            'paragraphs': ['This section summarizes the key requirements for the project.']
        },
        {
            'heading': 'Technical Design',
            'paragraphs': ['The system will implement REST APIs for account information retrieval. The API will authenticate users using OAuth 2.0 and return JSON responses containing account details.']
        },
        {
            'heading': 'Functional Requirements',
            'paragraphs': ['The system shall provide secure authentication mechanisms. Users must be able to retrieve account information through API calls. Data validation must be performed on all inputs.']
        },
        {
            'heading': 'System Architecture',
            'paragraphs': ['The architecture consists of multiple microservices communicating through REST APIs. The database layer will handle data persistence and retrieval operations.']
        },
        {
            'heading': 'Conclusion',
            'paragraphs': ['This document has outlined the key design decisions and architectural considerations.']
        },
        {
            'heading': 'API Interface Design',
            'paragraphs': ['The API endpoints will follow RESTful conventions. Authentication will be handled through JWT tokens. Response formats will be standardized JSON structures.']
        },
        {
            'heading': 'Database Schema',
            'paragraphs': ['The database will contain tables for user accounts, transactions, and audit logs. Primary keys and foreign key relationships are defined.']
        }
    ]
    
    print("Original sections:")
    for i, section in enumerate(test_sections):
        print(f"{i+1}. {section['heading']}")
    
    print("\n" + "="*50)
    print("FILTERING RESULTS:")
    print("="*50)
    
    # Apply filtering
    filtered_sections = filter_functional_sections(test_sections)
    
    print(f"\nFiltered sections ({len(filtered_sections)} out of {len(test_sections)}):")
    for i, section in enumerate(filtered_sections):
        print(f"{i+1}. {section['heading']}")
    
    print(f"\nSUMMARY:")
    print(f"Original sections: {len(test_sections)}")
    print(f"Filtered sections: {len(filtered_sections)}")
    print(f"Excluded sections: {len(test_sections) - len(filtered_sections)}")
    
    # Expected results
    expected_functional_sections = [
        'Technical Design',
        'Functional Requirements', 
        'System Architecture',
        'API Interface Design',
        'Database Schema'
    ]
    
    actual_headings = [section['heading'] for section in filtered_sections]
    
    print(f"\nVERIFICATION:")
    print(f"Expected functional sections: {expected_functional_sections}")
    print(f"Actual filtered sections: {actual_headings}")
    
    # Check if filtering worked correctly
    success = True
    for expected in expected_functional_sections:
        if expected not in actual_headings:
            print(f"❌ Missing expected section: {expected}")
            success = False
    
    excluded_sections = ['Introduction', 'Requirements Summary', 'Conclusion']
    for excluded in excluded_sections:
        if excluded in actual_headings:
            print(f"❌ Should have excluded: {excluded}")
            success = False
    
    if success:
        print("✅ Section filtering is working correctly!")
    else:
        print("❌ Section filtering needs adjustment!")
    
    return success

if __name__ == "__main__":
    test_section_filtering()