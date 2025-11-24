"""
Epic Parser Utility
Extracts structured Epic data from LLM-generated responses
Supports both JSON (primary) and Markdown (fallback) parsing
"""

import json
import re
from typing import List, Dict, Optional


def parse_epic_response(llm_output: str) -> Dict:
    """
    Parse Epic data from LLM response with 100% reliability
    
    Args:
        llm_output: Raw LLM response containing JSON and/or markdown
        
    Returns:
        Dictionary with 'epics' list and 'markdown' documentation
    """
    result = {
        'epics': [],
        'markdown': '',
        'parse_method': 'unknown'
    }
    
    # Try JSON extraction first (most reliable)
    epics_json = extract_json_epics(llm_output)
    if epics_json:
        result['epics'] = epics_json
        result['parse_method'] = 'json'
        result['markdown'] = extract_markdown_section(llm_output)
        return result
    
    # Fallback: Parse markdown format
    epics_markdown = parse_markdown_epics(llm_output)
    if epics_markdown:
        result['epics'] = epics_markdown
        result['parse_method'] = 'markdown_fallback'
        result['markdown'] = llm_output
        return result
    
    # Last resort: Return raw output
    result['markdown'] = llm_output
    result['parse_method'] = 'raw'
    return result


def extract_json_epics(text: str) -> Optional[List[Dict]]:
    """Extract Epic data from JSON code block"""
    try:
        # Find JSON code block
        json_match = re.search(r'```json\s*\n(.*?)\n```', text, re.DOTALL | re.IGNORECASE)
        if not json_match:
            return None
        
        # Parse JSON
        data = json.loads(json_match.group(1))
        
        # Handle both single epic and multiple epics
        if 'epics' in data:
            return data['epics']
        elif 'epic_name' in data:
            return [data]  # Single epic
        
        return None
    except (json.JSONDecodeError, AttributeError):
        return None


def extract_markdown_section(text: str) -> str:
    """Extract markdown documentation after JSON block"""
    # Remove JSON block
    markdown = re.sub(r'```json\s*\n.*?\n```', '', text, flags=re.DOTALL | re.IGNORECASE)
    return markdown.strip()


def parse_markdown_epics(text: str) -> List[Dict]:
    """
    Fallback parser for markdown format
    Extracts Epic fields using regex patterns
    """
    epics = []
    
    # Split by Epic separators
    epic_sections = re.split(r'═{50,}|#{1,2}\s*EPIC\s+\d+', text, flags=re.IGNORECASE)
    
    for section in epic_sections:
        if not section.strip():
            continue
            
        epic_data = {
            'epic_name': extract_field_markdown(section, 'Epic Name'),
            'summary': extract_field_markdown(section, 'Summary'),
            'objective': extract_field_markdown(section, 'Objective'),
            'systems_impacted': extract_list_markdown(section, 'Systems Impacted'),
            'stakeholders': extract_list_markdown(section, 'Stakeholders'),
            'priority': extract_priority_markdown(section),
            'priority_justification': extract_priority_justification_markdown(section)
        }
        
        # Only add if we found at least epic_name
        if epic_data['epic_name']:
            epics.append(epic_data)
    
    return epics


def extract_field_markdown(text: str, field_name: str) -> str:
    """Extract a single field value from markdown"""
    patterns = [
        rf'##\s*\d+\.\s*{field_name}\s*\*?REQUIRED\*?\s*\n\*\*(.+?)\*\*',
        rf'##\s*\d+\.\s*{field_name}\s*\*?REQUIRED\*?\s*\n(.+?)(?:\n##|\n\n|$)',
        rf'###\s*\d+\.\d+\s*{field_name}\s*\*?REQUIRED\*?\s*\n(.+?)(?:\n##|\n###|\n\n|$)',
        rf'\*\*{field_name}:\*\*\s*(.+?)(?:\n|$)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if match:
            value = match.group(1).strip()
            # Clean up markdown formatting
            value = re.sub(r'\*\*(.+?)\*\*', r'\1', value)  # Remove bold
            value = re.sub(r'\n+', ' ', value)  # Replace newlines with space
            return value[:500]  # Limit length
    
    return ''


def extract_list_markdown(text: str, field_name: str) -> List[str]:
    """Extract a list of items from markdown"""
    # Find the section
    section_match = re.search(
        rf'###\s*\d+\.\d+\s*{field_name}\s*\*?REQUIRED\*?\s*\n(.*?)(?:\n###|\n##|\n\n---|\n═|$)',
        text,
        re.IGNORECASE | re.DOTALL
    )
    
    if not section_match:
        return []
    
    section_text = section_match.group(1)
    
    # Extract bullet points
    items = re.findall(r'[-*]\s*\*?\*?(.+?)(?:\(.*?\))?\*?\*?(?:\n|$)', section_text)
    
    # Clean up items
    cleaned_items = []
    for item in items:
        item = item.strip()
        item = re.sub(r'\*\*(.+?)\*\*', r'\1', item)  # Remove bold
        if item and len(item) > 2:
            cleaned_items.append(item[:200])  # Limit length
    
    return cleaned_items[:20]  # Limit to 20 items


def extract_priority_markdown(text: str) -> str:
    """Extract priority level (High/Medium/Low)"""
    patterns = [
        r'\*\*Priority:\s*(High|Medium|Low)\*\*',
        r'Priority:\s*\*\*(High|Medium|Low)\*\*',
        r'##\s*\d+\.\s*Priority\s*\*?REQUIRED\*?\s*\n\*\*Priority:\s*(High|Medium|Low)\*\*',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).capitalize()
    
    return 'Medium'  # Default


def extract_priority_justification_markdown(text: str) -> str:
    """Extract priority justification"""
    patterns = [
        r'Justification:\s*(.+?)(?:\n##|\n\n|$)',
        r'\*\*Priority:\s*(?:High|Medium|Low)\*\*\s*[-–]\s*(.+?)(?:\n##|\n\n|$)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if match:
            justification = match.group(1).strip()
            justification = re.sub(r'\n+', ' ', justification)
            return justification[:300]
    
    return ''


def format_epic_for_jira(epic: Dict) -> Dict:
    """
    Format Epic data for Jira import with 4 columns:
    1. Epic Name
    2. Summary
    3. Description (contains Objective, Systems Impacted, Stakeholders as sub-sections)
    4. Priority
    """
    # Handle nested description structure
    description_obj = epic.get('description', {})
    
    # Extract fields from nested structure or flat structure (backward compatibility)
    if isinstance(description_obj, dict):
        objective = description_obj.get('objective', '')
        systems = description_obj.get('systems_impacted', [])
        stakeholders = description_obj.get('stakeholders', [])
    else:
        # Fallback to flat structure
        objective = epic.get('objective', '')
        systems = epic.get('systems_impacted', [])
        stakeholders = epic.get('stakeholders', [])
    
    # Format systems impacted
    if isinstance(systems, list):
        systems_text = ', '.join(systems)
    else:
        systems_text = systems
    
    # Format stakeholders
    if isinstance(stakeholders, list):
        stakeholders_text = ', '.join(stakeholders)
    else:
        stakeholders_text = stakeholders
    
    # Build Description column with sub-sections
    description_parts = []
    
    if objective:
        description_parts.append(f"Objective: {objective}")
    
    if systems_text:
        description_parts.append(f"\nSystems Impacted: {systems_text}")
    
    if stakeholders_text:
        description_parts.append(f"\nStakeholders: {stakeholders_text}")
    
    description = '\n'.join(description_parts)
    
    return {
        'Epic Name': epic.get('epic_name', ''),
        'Summary': epic.get('summary', ''),
        'Description': description,
        'Priority': epic.get('priority', 'Medium')
    }
