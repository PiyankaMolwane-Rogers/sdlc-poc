#!/usr/bin/env python3
"""
Test the new filtering functionality
"""

import sys
import os

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from TestCaseGeneration.test_case.views import filter_non_functional_sections

def test_new_filtering():
    """Test the new filtering functionality"""
    
    # Sections from your actual Excel output
    test_sections = [
        {'heading': 'Introduction', 'paragraphs': ['Introduction content']},
        {'heading': 'Requirements Summary', 'paragraphs': ['Summary content']},
        {'heading': 'Technical Design', 'paragraphs': ['Technical design content']},
        {'heading': 'Functional Requirements', 'paragraphs': ['Functional requirements content']},
        {'heading': 'System Design', 'paragraphs': ['System design content']},
        {'heading': 'Non-Functional Requirements', 'paragraphs': ['Non-functional requirements content']},
        {'heading': 'System Architecture', 'paragraphs': ['Architecture content']},
        {'heading': 'API Interface Design', 'paragraphs': ['API design content']},
        {'heading': 'Database Design', 'paragraphs': ['Database design content']},
        {'heading': 'Conclusion', 'paragraphs': ['Conclusion content']},
    ]
    
    print("TESTING NEW FILTERING LOGIC")
    print("="*50)
    
    filtered_sections = filter_non_functional_sections(test_sections)
    
    print(f"\nRESULTS:")
    print(f"Original: {len(test_sections)} sections")
    print(f"Filtered: {len(filtered_sections)} sections")
    
    print(f"\nIncluded sections:")
    for section in filtered_sections:
        print(f"  ✓ {section['heading']}")
    
    excluded = [s['heading'] for s in test_sections if s not in filtered_sections]
    print(f"\nExcluded sections:")
    for heading in excluded:
        print(f"  ✗ {heading}")

if __name__ == "__main__":
    test_new_filtering()