"""
Advanced Semantic Chunking - AI-Powered
Works with ANY document structure (structured or unstructured)
"""

def semantic_chunk_with_ai(document_text, llm_function, max_chunk_size=25000):
    """
    Use AI to intelligently chunk document based on semantic meaning
    Works with structured AND unstructured documents
    """
    print(f"\n🧠 [SEMANTIC_CHUNKER] AI-powered chunking started")
    print(f"📄 Document size: {len(document_text)} chars")
    
    # Step 1: If document is small enough, return as-is
    if len(document_text) <= max_chunk_size:
        print(f"✅ Document fits in single chunk")
        return [document_text]
    
    # Step 2: Use AI to identify semantic boundaries
    print(f"🤖 Step 1: AI analyzing document structure...")
    boundaries = _identify_semantic_boundaries_with_ai(document_text, llm_function)
    
    # Step 3: Create chunks based on AI-identified boundaries
    print(f"📦 Step 2: Creating chunks from {len(boundaries)} boundaries...")
    chunks = _create_chunks_from_boundaries(document_text, boundaries, max_chunk_size)
    
    print(f"✅ Created {len(chunks)} semantic chunks")
    for i, chunk in enumerate(chunks):
        print(f"   Chunk {i+1}: {len(chunk)} chars")
    
    return chunks


def _identify_semantic_boundaries_with_ai(document_text, llm_function):
    """
    Use AI to identify where document topics change
    Returns list of character positions where new topics begin
    """
    # Split document into overlapping windows for analysis
    window_size = 5000
    overlap = 500
    windows = []
    
    for i in range(0, len(document_text), window_size - overlap):
        window = document_text[i:i + window_size]
        if len(window) > 1000:  # Skip tiny fragments
            windows.append({
                'start': i,
                'end': i + len(window),
                'text': window
            })
    
    print(f"   Analyzing {len(windows)} windows...")
    
    # Analyze each window with AI
    boundaries = [0]  # Always start at beginning
    
    for i, window in enumerate(windows):
        if i == 0:
            continue  # Skip first window
        
        # Ask AI if this window starts a new topic
        prompt = f"""Analyze if this text segment starts a NEW major topic/section:

TEXT:
{window['text'][:1000]}

Answer with JSON only:
{{
    "is_new_topic": true/false,
    "topic_name": "brief topic name",
    "confidence": 0.0-1.0
}}"""
        
        try:
            response = llm_function(prompt)
            import json
            result = json.loads(response)
            
            if result.get('is_new_topic') and result.get('confidence', 0) > 0.7:
                boundaries.append(window['start'])
                print(f"   ✅ Boundary found at {window['start']}: {result.get('topic_name')}")
        except:
            # If AI fails, use fallback
            pass
    
    boundaries.append(len(document_text))  # Always end at document end
    return boundaries


def _create_chunks_from_boundaries(document_text, boundaries, max_chunk_size):
    """
    Create chunks from AI-identified boundaries, respecting size limits
    """
    chunks = []
    current_chunk_start = 0
    
    for i in range(1, len(boundaries)):
        boundary = boundaries[i]
        chunk_size = boundary - current_chunk_start
        
        # If chunk is too large, split it further
        if chunk_size > max_chunk_size:
            # Split large chunk by sentences
            large_chunk = document_text[current_chunk_start:boundary]
            sub_chunks = _split_by_sentences(large_chunk, max_chunk_size)
            chunks.extend(sub_chunks)
        else:
            chunk = document_text[current_chunk_start:boundary]
            chunks.append(chunk.strip())
        
        current_chunk_start = boundary
    
    return chunks


def _split_by_sentences(text, max_size):
    """
    Fallback: Split text by sentences when AI boundaries create chunks that are too large
    """
    import re
    
    # Split by sentence endings
    sentences = re.split(r'(?<=[.!?])\s+', text)
    
    chunks = []
    current_chunk = ""
    
    for sentence in sentences:
        if len(current_chunk) + len(sentence) > max_size:
            if current_chunk:
                chunks.append(current_chunk.strip())
            current_chunk = sentence
        else:
            current_chunk += " " + sentence if current_chunk else sentence
    
    if current_chunk:
        chunks.append(current_chunk.strip())
    
    return chunks


def sliding_window_chunk(document_text, window_size=20000, overlap=2000):
    """
    Alternative: Sliding window approach with overlap
    Ensures no context is lost between chunks
    """
    print(f"\n🪟 [SLIDING_WINDOW] Chunking with overlap")
    print(f"   Window: {window_size} chars, Overlap: {overlap} chars")
    
    chunks = []
    start = 0
    
    while start < len(document_text):
        end = start + window_size
        chunk = document_text[start:end]
        
        # Find sentence boundary for clean cut
        if end < len(document_text):
            last_period = chunk.rfind('.')
            last_newline = chunk.rfind('\n')
            cut_point = max(last_period, last_newline)
            
            if cut_point > window_size * 0.8:  # At least 80% of window
                chunk = chunk[:cut_point + 1]
                end = start + cut_point + 1
        
        chunks.append(chunk.strip())
        print(f"   Chunk {len(chunks)}: {len(chunk)} chars (start: {start})")
        
        # Move to next window with overlap
        start = end - overlap
        
        if start >= len(document_text):
            break
    
    print(f"✅ Created {len(chunks)} overlapping chunks")
    return chunks


def hybrid_intelligent_chunk(document_text, llm_function, max_chunk_size=25000):
    """
    BEST APPROACH: Hybrid strategy
    1. Try regex patterns (fast)
    2. If fails, use AI semantic analysis (smart)
    3. If fails, use sliding window (safe)
    """
    print(f"\n🎯 [HYBRID_CHUNKER] Starting intelligent chunking")
    
    # Strategy 1: Try structured patterns (fast)
    print(f"📋 Strategy 1: Checking for structured content...")
    if _has_structure(document_text):
        print(f"✅ Structured content detected, using pattern-based chunking")
        from app.DocumentProcessor.document_chunker import chunk_document_by_sections
        return chunk_document_by_sections(document_text, max_chunk_size)
    
    # Strategy 2: Use AI semantic analysis (smart)
    print(f"🧠 Strategy 2: No clear structure, using AI semantic analysis...")
    try:
        chunks = semantic_chunk_with_ai(document_text, llm_function, max_chunk_size)
        if len(chunks) > 1:
            print(f"✅ AI semantic chunking successful")
            return chunks
    except Exception as e:
        print(f"⚠️ AI chunking failed: {e}")
    
    # Strategy 3: Sliding window with overlap (safe fallback)
    print(f"🪟 Strategy 3: Using sliding window with overlap (safe fallback)")
    return sliding_window_chunk(document_text, max_chunk_size, overlap=2000)


def _has_structure(text):
    """
    Detect if document has clear structure (headers, sections, etc.)
    """
    import re
    
    # Check for markdown headers
    header_count = len(re.findall(r'\n#{1,6}\s+.+', text))
    
    # Check for numbered sections
    numbered_sections = len(re.findall(r'\n\d+\.\s+[A-Z]', text))
    
    # Check for clear section markers
    section_markers = len(re.findall(r'\n(Section|Chapter|Part)\s+\d+', text, re.IGNORECASE))
    
    total_indicators = header_count + numbered_sections + section_markers
    
    # If we find enough structure indicators, consider it structured
    has_structure = total_indicators > 5
    
    print(f"   Headers: {header_count}, Numbered: {numbered_sections}, Markers: {section_markers}")
    print(f"   Structure detected: {has_structure}")
    
    return has_structure


def extract_relevant_content_with_ai(document_text, llm_function, max_output_size=50000):
    """
    Use AI to extract only relevant content for HLD generation
    Better than keyword matching
    """
    print(f"\n🎯 [AI_EXTRACTOR] Extracting relevant content with AI")
    
    # If document is small, return as-is
    if len(document_text) <= max_output_size:
        return document_text
    
    # Split into chunks for analysis
    chunk_size = 10000
    chunks = [document_text[i:i+chunk_size] for i in range(0, len(document_text), chunk_size)]
    
    print(f"   Analyzing {len(chunks)} chunks for relevance...")
    
    relevant_chunks = []
    
    for i, chunk in enumerate(chunks):
        prompt = f"""Analyze if this text is relevant for generating a High-Level Design document.

Relevant content includes:
- System architecture
- Integration flows
- API specifications
- Technical requirements
- Test scenarios
- Error handling

TEXT:
{chunk[:2000]}

Answer with JSON only:
{{
    "is_relevant": true/false,
    "relevance_score": 0.0-1.0,
    "reason": "brief explanation"
}}"""
        
        try:
            response = llm_function(prompt)
            import json
            result = json.loads(response)
            
            if result.get('is_relevant') and result.get('relevance_score', 0) > 0.6:
                relevant_chunks.append(chunk)
                print(f"   ✅ Chunk {i+1} relevant: {result.get('reason')}")
            else:
                print(f"   ❌ Chunk {i+1} skipped: {result.get('reason')}")
        except:
            # If AI fails, keep chunk to be safe
            relevant_chunks.append(chunk)
    
    combined = "\n\n".join(relevant_chunks)
    
    # If still too large, truncate intelligently
    if len(combined) > max_output_size:
        combined = combined[:max_output_size]
        # Find last sentence
        last_period = combined.rfind('.')
        if last_period > max_output_size * 0.9:
            combined = combined[:last_period + 1]
    
    print(f"✅ Extracted {len(combined)} chars from {len(document_text)} chars")
    return combined
