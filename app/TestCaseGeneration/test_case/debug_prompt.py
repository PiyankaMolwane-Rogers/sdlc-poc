"""
Debug utility to print and log the exact prompt and context being sent to LLM
"""
import os
import json
from datetime import datetime

def print_prompt_debug(context, document_content, version_type, mode="standard"):
    """
    Print the exact prompt and context that will be sent to the LLM
    
    Args:
        context: Background context string
        document_content: The document content (HLD/User Story/Test Scenario)
        version_type: Type of document (hld/user_story/test_scenario/sit)
        mode: Processing mode (standard/light/batch)
    """
    from app.TestCaseGeneration.test_case.prompt_config import get_optimized_prompt
    
    print("\n" + "="*80)
    print("🔍 DEBUG: PROMPT AND CONTEXT BEING SENT TO LLM")
    print("="*80)
    
    # Print metadata
    print(f"\n📋 METADATA:")
    print(f"   Version Type: {version_type}")
    print(f"   Processing Mode: {mode}")
    print(f"   Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Print context
    print(f"\n📝 CONTEXT (Background Information):")
    print(f"   Length: {len(context)} characters")
    print(f"   Preview (first 500 chars):")
    print("-" * 80)
    print(context[:500] if context else "(No context provided)")
    if len(context) > 500:
        print(f"... (truncated, {len(context) - 500} more characters)")
    print("-" * 80)
    
    # Print document content
    print(f"\n📄 DOCUMENT CONTENT:")
    print(f"   Length: {len(document_content)} characters")
    print(f"   Preview (first 500 chars):")
    print("-" * 80)
    print(document_content[:500] if document_content else "(No document content)")
    if len(document_content) > 500:
        print(f"... (truncated, {len(document_content) - 500} more characters)")
    print("-" * 80)
    
    # Generate and print the full prompt
    print(f"\n🤖 FULL PROMPT BEING SENT TO LLM:")
    print("=" * 80)
    
    try:
        full_prompt = get_optimized_prompt(
            mode=mode,
            version_type=version_type,
            context=context,
            ref_content=document_content
        )
        
        print(f"   Total Prompt Length: {len(full_prompt)} characters")
        print(f"\n   Full Prompt Content:")
        print("-" * 80)
        print(full_prompt)
        print("-" * 80)
        
        # Save to file for detailed inspection
        debug_dir = "debug_logs"
        os.makedirs(debug_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        debug_file = os.path.join(debug_dir, f"prompt_debug_{version_type}_{timestamp}.txt")
        
        with open(debug_file, 'w', encoding='utf-8') as f:
            f.write("="*80 + "\n")
            f.write("PROMPT DEBUG LOG\n")
            f.write("="*80 + "\n\n")
            f.write(f"Version Type: {version_type}\n")
            f.write(f"Processing Mode: {mode}\n")
            f.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            f.write("="*80 + "\n")
            f.write("CONTEXT\n")
            f.write("="*80 + "\n")
            f.write(context if context else "(No context)\n")
            f.write("\n\n")
            
            f.write("="*80 + "\n")
            f.write("DOCUMENT CONTENT\n")
            f.write("="*80 + "\n")
            f.write(document_content if document_content else "(No document content)\n")
            f.write("\n\n")
            
            f.write("="*80 + "\n")
            f.write("FULL PROMPT TO LLM\n")
            f.write("="*80 + "\n")
            f.write(full_prompt)
            f.write("\n")
        
        print(f"\n💾 Debug log saved to: {debug_file}")
        
    except Exception as e:
        print(f"\n❌ Error generating prompt: {e}")
        import traceback
        print(traceback.format_exc())
    
    print("\n" + "="*80)
    print("END OF DEBUG OUTPUT")
    print("="*80 + "\n")
    
    return full_prompt if 'full_prompt' in locals() else None


def print_sit_prompt_debug(context, sit_document):
    """
    Specialized debug function for SIT test case generation
    """
    print("\n" + "="*80)
    print("🔍 DEBUG: SIT PROMPT AND CONTEXT")
    print("="*80)
    
    print(f"\n📝 CONTEXT:")
    print(f"   Length: {len(context)} characters")
    print(f"   Content: {context[:300]}...")
    
    print(f"\n📄 SIT DOCUMENT:")
    print(f"   Length: {len(sit_document)} characters")
    print(f"   Preview: {sit_document[:500]}...")
    
    from app.TestCaseGeneration.test_case.prompt_config import build_sit_prompt
    
    full_prompt = build_sit_prompt(context=context, sit_content=sit_document)
    
    print(f"\n🤖 FULL SIT PROMPT:")
    print(f"   Length: {len(full_prompt)} characters")
    print("-" * 80)
    print(full_prompt)
    print("-" * 80)
    
    # Save to file
    debug_dir = "debug_logs"
    os.makedirs(debug_dir, exist_ok=True)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    debug_file = os.path.join(debug_dir, f"sit_prompt_debug_{timestamp}.txt")
    
    with open(debug_file, 'w', encoding='utf-8') as f:
        f.write("SIT PROMPT DEBUG\n")
        f.write("="*80 + "\n\n")
        f.write(f"Context:\n{context}\n\n")
        f.write(f"SIT Document:\n{sit_document}\n\n")
        f.write(f"Full Prompt:\n{full_prompt}\n")
    
    print(f"\n💾 SIT debug log saved to: {debug_file}")
    print("="*80 + "\n")
    
    return full_prompt
