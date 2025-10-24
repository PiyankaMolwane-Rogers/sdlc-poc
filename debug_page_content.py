#!/usr/bin/env python3
"""
Debug Page Content - See what's actually on each page
"""

import fitz  # PyMuPDF
import os

def debug_page_content(pdf_path):
    """Show actual content of each page to understand what's useful"""
    
    print("🔍 DEBUGGING PAGE CONTENT")
    print("=" * 60)
    
    doc = fitz.open(pdf_path)
    total_pages = len(doc)
    
    for page_num in range(total_pages):
        page = doc[page_num]
        text = page.get_text()
        
        print(f"\n📄 PAGE {page_num + 1}:")
        print("-" * 40)
        print(f"Word Count: {len(text.split())}")
        print(f"Character Count: {len(text)}")
        print("\nContent Preview (first 300 chars):")
        print(f"'{text[:300]}...'")
        print("\nContent Preview (last 200 chars):")
        print(f"'...{text[-200:]}'")
        
        # Check for specific useful patterns
        useful_patterns = {
            'Cookie Banner Text': any(term in text.lower() for term in ['use of cookies', 'cookie banner', 'cookies our site']),
            'QA Environment': any(term in text.lower() for term in ['qa2-account-business', 'qa environment', 'test environment']),
            'Test Steps': any(term in text.lower() for term in ['test case', 'test step', 'verify', 'validate']),
            'URLs/Endpoints': any(term in text.lower() for term in ['https://', 'rogers.com', 'privacy-policy']),
            'Cookie Names': any(term in text.lower() for term in ['analyticssynchistory', 'usermatchhistory', 'visitor_info']),
            'Requirements': any(term in text.lower() for term in ['requirement', 'must', 'shall', 'should']),
            'French Content': any(term in text.lower() for term in ['utilisation', 'fichiers témoins', 'français']),
        }
        
        print("\nUseful Pattern Detection:")
        for pattern, found in useful_patterns.items():
            status = "✅" if found else "❌"
            print(f"  {status} {pattern}")
        
        print("=" * 60)
    
    doc.close()

if __name__ == "__main__":
    pdf_path = r"C:\Users\MA001091293\Desktop\2025-07 Rogers(FBMC)\sdlc-poc-keycvault\mgmt-ai-sdlc\UnisonPortal_Cookies_Solution_Guide_0.2.pdf"
    
    if os.path.exists(pdf_path):
        debug_page_content(pdf_path)
    else:
        print(f"❌ PDF not found: {pdf_path}")