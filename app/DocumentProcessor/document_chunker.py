"""
Document Chunking Utility
Splits large documents into semantic chunks for processing
"""
import re

def chunk_document_by_sections(document_text, max_chunk_size=25000):
    """
    Split document into chunks by sections, keeping sections together
    """
    print(f"\n📦 [CHUNKER] Chunking document ({len(document_text)} chars)")
    
    # Try to split by major sections (##, ###, etc.)
    sections = re.split(r'\n(?=#{1,3}\s)', document_text)
    
    chunks = []
    current_chunk = ""
    
    for section in sections:
        section_size = len(section)
        
        # If single section is too large, split it
        if section_size > max_chunk_size:
            if current_chunk:
                chunks.append(current_chunk.strip())
                current_chunk = ""
            
            # Split large section by paragraphs
            sub_chunks = chunk_large_section(section, max_chunk_size)
            chunks.extend(sub_chunks)
        
        # If adding section exceeds limit, save current chunk
        elif len(current_chunk) + section_size > max_chunk_size:
            if current_chunk:
                chunks.append(current_chunk.strip())
            current_chunk = section
        
        # Add section to current chunk
        else:
            current_chunk += "\n" + section if current_chunk else section
    
    # Add remaining chunk
    if current_chunk:
        chunks.append(current_chunk.strip())
    
    print(f"✅ [CHUNKER] Created {len(chunks)} chunks")
    for i, chunk in enumerate(chunks):
        print(f"   Chunk {i+1}: {len(chunk)} chars")
    
    return chunks

def chunk_large_section(section, max_chunk_size=25000):
    """
    Split a large section by paragraphs
    """
    paragraphs = section.split('\n\n')
    chunks = []
    current_chunk = ""
    
    for para in paragraphs:
        if len(current_chunk) + len(para) > max_chunk_size:
            if current_chunk:
                chunks.append(current_chunk.strip())
            current_chunk = para
        else:
            current_chunk += "\n\n" + para if current_chunk else para
    
    if current_chunk:
        chunks.append(current_chunk.strip())
    
    return chunks

def extract_relevant_sections(document_text, target_sections=None):
    """
    Extract only relevant sections from document
    """
    if not target_sections:
        target_sections = [
            "Integration", "Flow", "API", "Interface", 
            "Architecture", "Design", "Requirements",
            "SIT", "Test", "Scenario", "Error", "Handling"
        ]
    
    print(f"\n🎯 [EXTRACTOR] Extracting relevant sections")
    print(f"   Target keywords: {target_sections}")
    
    # Split by sections
    sections = re.split(r'\n(?=#{1,3}\s)', document_text)
    relevant_sections = []
    
    for section in sections:
        # Check if section contains any target keyword
        section_lower = section.lower()
        if any(keyword.lower() in section_lower for keyword in target_sections):
            relevant_sections.append(section)
            # Get section title
            title_match = re.match(r'#{1,3}\s+(.+)', section)
            title = title_match.group(1) if title_match else "Unknown"
            print(f"   ✅ Found: {title[:50]}")
    
    combined = "\n\n".join(relevant_sections)
    print(f"📊 [EXTRACTOR] Extracted {len(relevant_sections)} sections ({len(combined)} chars)")
    
    return combined if combined else document_text[:30000]
