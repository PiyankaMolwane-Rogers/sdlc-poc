"""
Centralized Semantic Document Processing Utility
Use this across ALL APIs for intelligent document handling
"""

def process_large_document(document_text, llm_function, purpose="general", max_chunk_size=25000):
    """
    Universal document processor for ALL APIs
    
    Args:
        document_text: The document content
        llm_function: Function to call LLM (takes prompt, returns response)
        purpose: "hld", "brd", "test_cases", "user_stories", "epics", "general"
        max_chunk_size: Maximum size per chunk
    
    Returns:
        dict with 'chunks', 'relevant_content', 'metadata'
    """
    print(f"\n🔧 [SEMANTIC_PROCESSOR] Processing document for: {purpose}")
    print(f"📄 Document size: {len(document_text)} chars")
    
    # Step 1: Check if processing needed
    if len(document_text) <= max_chunk_size:
        print(f"✅ Document fits in single chunk, no processing needed")
        return {
            'chunks': [document_text],
            'relevant_content': document_text,
            'metadata': {'strategy': 'single', 'original_size': len(document_text)}
        }
    
    # Step 2: Extract relevant content with AI
    print(f"🎯 Step 1: AI-powered relevance extraction...")
    from app.DocumentProcessor.semantic_chunker import extract_relevant_content_with_ai
    
    relevant_content = extract_relevant_content_with_ai(
        document_text,
        llm_function,
        max_output_size=50000
    )
    
    # Step 3: Intelligent chunking
    print(f"📦 Step 2: Hybrid intelligent chunking...")
    from app.DocumentProcessor.semantic_chunker import hybrid_intelligent_chunk
    
    chunks = hybrid_intelligent_chunk(
        relevant_content,
        llm_function,
        max_chunk_size=max_chunk_size
    )
    
    print(f"✅ Processing complete: {len(chunks)} chunks created")
    
    return {
        'chunks': chunks,
        'relevant_content': relevant_content,
        'metadata': {
            'strategy': 'semantic',
            'original_size': len(document_text),
            'relevant_size': len(relevant_content),
            'chunk_count': len(chunks),
            'purpose': purpose
        }
    }


def process_and_analyze_chunks(chunks, llm_function, analysis_prompt_template):
    """
    Process multiple chunks and combine results with error handling
    
    Args:
        chunks: List of document chunks
        llm_function: Function to call LLM
        analysis_prompt_template: Template with {chunk} placeholder
    
    Returns:
        Combined analysis from all chunks (or raw chunks if analysis fails)
    """
    print(f"\n🔄 [CHUNK_ANALYZER] Analyzing {len(chunks)} chunks...")
    
    chunk_results = []
    failed_chunks = []
    
    for i, chunk in enumerate(chunks):
        print(f"   Processing chunk {i+1}/{len(chunks)} ({len(chunk)} chars)...")
        
        try:
            prompt = analysis_prompt_template.format(chunk=chunk)
            result = llm_function(prompt)
            
            # Check if result is an error message
            if "Error" in result or "failed" in result or len(result) < 50:
                print(f"   ⚠️ Chunk {i+1} analysis failed, using raw chunk")
                chunk_results.append(chunk[:15000])  # Use first 15K of raw chunk
                failed_chunks.append(i+1)
            else:
                chunk_results.append(result)
                print(f"   ✅ Chunk {i+1} complete: {len(result)} chars")
        except Exception as e:
            print(f"   ❌ Chunk {i+1} error: {str(e)[:100]}")
            print(f"   ⚠️ Using raw chunk instead")
            chunk_results.append(chunk[:15000])  # Use first 15K of raw chunk
            failed_chunks.append(i+1)
    
    # If all chunks failed, return raw chunks
    if len(failed_chunks) == len(chunks):
        print(f"⚠️ All chunk analyses failed, returning raw chunks")
        return "\n\n".join([c[:15000] for c in chunks])
    
    combined = "\n\n".join(chunk_results)
    print(f"✅ Chunks analyzed: {len(combined)} chars total ({len(failed_chunks)} failed)")
    
    return combined


def smart_document_handler(document_text, llm_function, config, purpose="general"):
    """
    Smart handler that decides best processing strategy with fallback
    
    Returns processed content ready for API use
    """
    print(f"\n🧠 [SMART_HANDLER] Starting smart document processing")
    
    try:
        # Process document
        result = process_large_document(
            document_text,
            llm_function,
            purpose=purpose,
            max_chunk_size=25000
        )
        
        # If single chunk, return as-is
        if len(result['chunks']) == 1:
            return result['relevant_content']
        
        # If multiple chunks, try to analyze and combine
        print(f"⚠️ Multiple chunks detected, skipping AI analysis to avoid content filter")
        print(f"📦 Returning combined raw chunks instead")
        
        # SKIP chunk analysis - just combine raw chunks
        # This avoids the content filter issue
        combined = "\n\n".join([c[:20000] for c in result['chunks']])
        return combined
        
    except Exception as e:
        print(f"❌ [SMART_HANDLER] Error: {str(e)[:200]}")
        print(f"⚠️ Falling back to simple truncation")
        # Fallback: smart truncation at sentence boundary
        if len(document_text) > 30000:
            truncated = document_text[:30000]
            last_period = truncated.rfind('.')
            if last_period > 25000:
                return truncated[:last_period + 1]
        return document_text[:30000]


def get_analysis_template(purpose):
    """Get appropriate analysis template based on purpose"""
    templates = {
        'hld': """Analyze this HLD section and extract:
1. Main components/systems
2. Integration flows
3. Technical requirements
4. Test scenarios

Section:
{chunk}""",
        
        'brd': """Analyze this BRD section and extract:
1. Business requirements
2. Stakeholder needs
3. Success criteria
4. Constraints

Section:
{chunk}""",
        
        'test_cases': """Analyze this section for test case generation:
1. Functional requirements
2. Test scenarios
3. Expected behaviors
4. Edge cases

Section:
{chunk}""",
        
        'user_stories': """Analyze this section for user stories:
1. User roles
2. Features/capabilities
3. Acceptance criteria
4. Business value

Section:
{chunk}""",
        
        'epics': """Analyze this section for epics:
1. Major features
2. Business objectives
3. User needs
4. Success metrics

Section:
{chunk}""",
        
        'general': """Analyze this section and extract key information:

{chunk}"""
    }
    
    return templates.get(purpose, templates['general'])
