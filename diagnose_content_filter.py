"""
DIAGNOSTIC TOOL: Identify Content Filter Issues
================================================

This script helps identify which parts of your document trigger
Azure OpenAI's content filter.
"""

import sys
import os
import re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.DocumentProcessor.azure_utils import read_file_azure


def analyze_content_for_filter_issues(content: str):
    """
    Analyze content for potential Azure content filter triggers
    """
    print("\n" + "="*80)
    print("CONTENT FILTER DIAGNOSTIC ANALYSIS")
    print("="*80)
    
    # Known problematic patterns
    problematic_patterns = {
        'Violent/Aggressive': [
            r'\bkill\b', r'\battack\b', r'\bexecute\b', r'\bexecution\b',
            r'\bweapon\b', r'\bgun\b', r'\bbomb\b', r'\bexplo\w+\b'
        ],
        'Sensitive Terms': [
            r'\bslave\b', r'\bmaster\b', r'\bblacklist\b', r'\bwhitelist\b'
        ],
        'Sexual Content': [
            r'\bsex\b', r'\bporn\b', r'\badult\b', r'\bintimate\b'
        ],
        'Self-Harm': [
            r'\bsuicide\b', r'\bharm\b', r'\bcut\b', r'\binjure\b'
        ],
        'Hate Speech': [
            r'\bhate\b', r'\bracist\b', r'\bdiscriminat\w+\b'
        ]
    }
    
    findings = {}
    total_issues = 0
    
    for category, patterns in problematic_patterns.items():
        matches = []
        for pattern in patterns:
            found = re.finditer(pattern, content, re.IGNORECASE)
            for match in found:
                # Get context (50 chars before and after)
                start = max(0, match.start() - 50)
                end = min(len(content), match.end() + 50)
                context = content[start:end]
                matches.append({
                    'word': match.group(),
                    'position': match.start(),
                    'context': context
                })
        
        if matches:
            findings[category] = matches
            total_issues += len(matches)
    
    # Display results
    print(f"\n📊 ANALYSIS RESULTS:")
    print(f"   Total potential issues found: {total_issues}\n")
    
    if total_issues == 0:
        print("✅ No obvious problematic patterns detected!")
        print("   The issue may be:")
        print("   1. Document structure/formatting")
        print("   2. Specific domain terminology")
        print("   3. APIM configuration issue")
    else:
        for category, matches in findings.items():
            print(f"\n⚠️  {category}: {len(matches)} occurrences")
            for i, match in enumerate(matches[:3], 1):  # Show first 3
                print(f"   {i}. '{match['word']}' at position {match['position']}")
                print(f"      Context: ...{match['context']}...")
            if len(matches) > 3:
                print(f"      ... and {len(matches) - 3} more")
    
    return findings


def suggest_sanitization(findings: dict):
    """
    Suggest sanitization strategies
    """
    if not findings:
        return
    
    print("\n" + "="*80)
    print("RECOMMENDED SANITIZATION")
    print("="*80)
    
    replacements = {
        'kill': 'terminate',
        'attack': 'attempt',
        'execute': 'run',
        'execution': 'operation',
        'slave': 'secondary',
        'master': 'primary',
        'blacklist': 'blocklist',
        'whitelist': 'allowlist'
    }
    
    print("\n📝 Suggested word replacements:")
    for original, replacement in replacements.items():
        print(f"   '{original}' → '{replacement}'")
    
    print("\n💡 The test file has been updated with automatic sanitization.")
    print("   Run the test again to see if it resolves the issue.")


def main():
    """
    Main diagnostic function
    """
    print("""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║              AZURE CONTENT FILTER DIAGNOSTIC TOOL                          ║
║                                                                            ║
║  This tool analyzes your document to identify potential content filter    ║
║  triggers and suggests sanitization strategies.                           ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
    """)
    
    # Read document
    file_path = "azure://undefined/tenant/1/input/input_document-1767706936752.pdf"
    print(f"\n📄 Reading document: {file_path}")
    
    try:
        content = read_file_azure(file_path)
        
        if not content or content == "NA":
            print("❌ Failed to read document")
            return
        
        print(f"✅ Document loaded: {len(content)} characters")
        
        # Analyze
        findings = analyze_content_for_filter_issues(content)
        
        # Suggest fixes
        suggest_sanitization(findings)
        
        print("\n" + "="*80)
        print("NEXT STEPS")
        print("="*80)
        print("\n1. Review the findings above")
        print("2. The test file now includes automatic sanitization")
        print("3. Run: python test_chunking_epic_generation.py")
        print("4. If issues persist, contact Azure support about content filter")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
