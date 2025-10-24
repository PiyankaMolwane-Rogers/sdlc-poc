"""
Document page analyzer script for UnisonPortal_Cookies_Solution_Guide
"""

import os
import json
import sys
import datetime
from app.TestCaseScenarioGeneration.test_care_scenario.ai_page_analyzer import analyze_document_pages_with_ai
import fitz  # PyMuPDF

def analyze_document(file_path, context=""):
    """
    Analyze document pages to determine which are useful and which are not.
    Returns detailed analysis results.
    """
    if not os.path.exists(file_path):
        return {"error": f"File not found: {file_path}"}
    
    try:
        # First try using the existing AI analyzer
        print(f"Starting AI page analysis for: {file_path}")
        
        # Get document metadata
        doc = fitz.open(file_path)
        total_pages = len(doc)
        
        # Process each page individually for detailed analysis
        page_analyses = []
        useful_pages = []
        not_useful_pages = []
        
        for page_num in range(total_pages):
            page = doc[page_num]
            text = page.get_text()
            page_number = page_num + 1
            
            # Skip empty pages
            if len(text.strip()) < 10:
                print(f"Page {page_number}: ⏭️ EMPTY (< 10 chars)")
                not_useful_pages.append({
                    "page_number": page_number,
                    "useful": False,
                    "reason": "Page is empty or contains minimal text"
                })
                continue
                
            # Create AI prompt for analysis
            prompt = f"""
You are an expert test case analyst specializing in cookie management solutions for web portals.

ANALYZE THIS PAGE FOR IMPORTANCE:

PAGE {page_number} CONTENT:
{text[:5000] if len(text) > 5000 else text}

DETERMINE IF THIS PAGE IS IMPORTANT:
1. Does this page contain technical specifications, requirements, or implementation details for cookie management?
2. Does it describe functionality, behavior, or user interactions related to cookies in web portals?
3. Does it contain security considerations, data handling practices, or compliance information?
4. Are there any testing approaches, validation criteria, or expected behaviors mentioned?

RESPOND WITH JSON:
{{
  "useful": true/false,
  "reason": "Detailed explanation of why this page is important or not",
  "key_content": "Brief description of the important content (if any)",
  "domain": "Technical domain this page relates to (e.g., security, UI, backend, etc.)",
  "important_elements": ["List", "of", "important", "elements", "found"]
}}
"""
            
            from app.ModelAdapter.azure.views import azure_adapter_view
            # Using a mock function for testing if needed
            def mock_ai_response(page_num):
                return '{"useful": true, "reason": "Mock analysis", "key_content": "Sample content", "domain": "Testing", "important_elements": ["Test"]}'
            
            try:
                # Call the AI service with our prompt
                print(f"Analyzing page {page_number}...")
                ai_response = azure_adapter_view(prompt)
                page_result = json.loads(ai_response)
                
                # Add page number to result
                page_result["page_number"] = page_number
                page_result["content_preview"] = text[:200].replace("\n", " ").strip() + "..."
                
                # Add to appropriate list based on usefulness
                if page_result.get("useful", False):
                    useful_pages.append(page_result)
                    print(f"Page {page_number}: ✅ IMPORTANT - {page_result.get('reason')[:100]}...")
                else:
                    not_useful_pages.append(page_result)
                    print(f"Page {page_number}: ❌ NOT IMPORTANT - {page_result.get('reason')[:100]}...")
                
                # Add to full analysis
                page_analyses.append(page_result)
                
            except Exception as e:
                print(f"Error analyzing page {page_number}: {e}")
                # Add minimal info if analysis fails
                page_analyses.append({
                    "page_number": page_number,
                    "error": str(e),
                    "content_preview": text[:200].replace("\n", " ").strip() + "..."
                })
        
        doc.close()
        
        # Create comprehensive results
        results = {
            "document": os.path.basename(file_path),
            "analysis_time": datetime.datetime.now().isoformat(),
            "total_pages": total_pages,
            "useful_pages_count": len(useful_pages),
            "not_useful_pages_count": len(not_useful_pages),
            "efficiency": round((len(useful_pages) / total_pages) * 100, 1) if total_pages > 0 else 0,
            "useful_pages": useful_pages,
            "not_useful_pages": not_useful_pages,
            "all_page_analyses": page_analyses
        }
        
        return results
        
    except Exception as e:
        return {"error": f"Analysis failed: {str(e)}"}

def main():
    if len(sys.argv) < 2:
        print("Usage: python document_analyzer.py <pdf_file_path> [context]")
        return
    
    file_path = sys.argv[1]
    context = sys.argv[2] if len(sys.argv) > 2 else "Analyze cookie management solutions for portal applications"
    
    # Create results directory
    results_dir = "analysis_results"
    os.makedirs(results_dir, exist_ok=True)
    
    # Run analysis
    results = analyze_document(file_path, context)
    
    # Save results to JSON file
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = os.path.join(results_dir, f"document_analysis_{timestamp}.json")
    
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n=== ANALYSIS SUMMARY ===")
    if "error" in results:
        print(f"ERROR: {results['error']}")
    else:
        print(f"Document: {results['document']}")
        print(f"Total Pages: {results['total_pages']}")
        print(f"Important Pages: {results['useful_pages_count']} ({results['efficiency']}%)")
        print(f"Results saved to: {output_file}")
        
        # Also create a markdown summary
        markdown_file = os.path.join(results_dir, f"document_analysis_{timestamp}.md")
        with open(markdown_file, 'w') as f:
            f.write(f"# Document Analysis Summary\n\n")
            f.write(f"**Document:** {results['document']}\n")
            f.write(f"**Analysis Time:** {results['analysis_time']}\n")
            f.write(f"**Total Pages:** {results['total_pages']}\n")
            f.write(f"**Important Pages:** {results['useful_pages_count']} ({results['efficiency']}%)\n\n")
            
            f.write(f"## Important Pages\n\n")
            for page in results['useful_pages']:
                f.write(f"### Page {page['page_number']}\n")
                f.write(f"**Reason:** {page.get('reason', 'Not specified')}\n")
                f.write(f"**Key Content:** {page.get('key_content', 'Not specified')}\n")
                f.write(f"**Domain:** {page.get('domain', 'Not specified')}\n")
                f.write(f"**Important Elements:**\n")
                for elem in page.get('important_elements', []):
                    f.write(f"- {elem}\n")
                f.write(f"**Content Preview:** {page.get('content_preview', '')}\n\n")
            
            f.write(f"## Not Important Pages\n\n")
            for page in results['not_useful_pages']:
                f.write(f"### Page {page['page_number']}\n")
                f.write(f"**Reason:** {page.get('reason', 'Not specified')}\n\n")
        
        print(f"Markdown summary saved to: {markdown_file}")

if __name__ == "__main__":
    main()