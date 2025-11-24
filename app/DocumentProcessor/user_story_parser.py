"""
User Story Parser Utility
Extracts structured User Story data from LLM-generated responses
Supports both JSON (primary) and Markdown (fallback) parsing
"""

import json
import re
from typing import List, Dict, Optional


def parse_user_story_response(llm_output: str) -> Dict:
    """
    Parse User Story data from LLM response with 100% reliability
    
    Args:
        llm_output: Raw LLM response containing JSON and/or markdown
        
    Returns:
        Dictionary with 'user_stories' list and 'markdown' documentation
    """
    result = {
        'user_stories': [],
        'markdown': '',
        'parse_method': 'unknown'
    }
    
    # Try JSON extraction first (most reliable)
    stories_json = extract_json_user_stories(llm_output)
    if stories_json:
        result['user_stories'] = stories_json
        result['parse_method'] = 'json'
        result['markdown'] = extract_markdown_section(llm_output)
        return result
    
    # Fallback: Parse markdown format
    stories_markdown = parse_markdown_user_stories(llm_output)
    if stories_markdown:
        result['user_stories'] = stories_markdown
        result['parse_method'] = 'markdown_fallback'
        result['markdown'] = llm_output
        return result
    
    # Last resort: Return raw output
    result['markdown'] = llm_output
    result['parse_method'] = 'raw'
    return result


def extract_json_user_stories(text: str) -> Optional[List[Dict]]:
    """Extract User Story data from JSON code block"""
    try:
        # Find JSON code block
        json_match = re.search(r'```json\s*\n(.*?)\n```', text, re.DOTALL | re.IGNORECASE)
        if not json_match:
            return None
        
        # Parse JSON
        data = json.loads(json_match.group(1))
        
        # Handle both single story and multiple stories
        if 'user_stories' in data:
            return data['user_stories']
        elif 'story_id' in data:
            return [data]  # Single story
        
        return None
    except (json.JSONDecodeError, AttributeError):
        return None


def extract_markdown_section(text: str) -> str:
    """Extract markdown documentation after JSON block"""
    # Remove JSON block
    markdown = re.sub(r'```json\s*\n.*?\n```', '', text, flags=re.DOTALL | re.IGNORECASE)
    return markdown.strip()


def parse_markdown_user_stories(text: str) -> List[Dict]:
    """
    Fallback parser for markdown table format
    Extracts User Story fields using regex patterns
    """
    stories = []
    
    # Try to find markdown table
    table_match = re.search(
        r'\|\s*Story ID\s*\|.*?\n\|[-\s|]+\n(.*?)(?:\n\n|$)',
        text,
        re.DOTALL | re.IGNORECASE
    )
    
    if not table_match:
        return stories
    
    table_content = table_match.group(1)
    
    # Parse each row
    rows = re.findall(r'\|\s*([^|]+)\s*\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|', table_content)
    
    for row in rows:
        if len(row) >= 5:
            story_id = row[0].strip()
            description = row[1].strip()
            acceptance_criteria_text = row[2].strip()
            obstacles_text = row[3].strip()
            priority = row[4].strip()
            
            # Parse acceptance criteria (split by <br> or newlines)
            acceptance_criteria = parse_list_from_text(acceptance_criteria_text)
            
            # Parse obstacles
            obstacles = parse_list_from_text(obstacles_text)
            
            if story_id and description:
                stories.append({
                    'story_id': story_id,
                    'description': description,
                    'acceptance_criteria': acceptance_criteria,
                    'potential_obstacles': obstacles,
                    'priority': priority
                })
    
    return stories


def parse_list_from_text(text: str) -> List[str]:
    """Parse a list from text with various separators"""
    # Split by <br>, newlines, or bullet points
    items = re.split(r'<br>|<br/>|\n|-\s*', text)
    
    # Clean and filter
    cleaned = []
    for item in items:
        item = item.strip()
        item = re.sub(r'^\*\*|\*\*$', '', item)  # Remove bold markers
        if item and len(item) > 2:
            cleaned.append(item)
    
    return cleaned if cleaned else ["Not specified"]


def format_user_story_for_output(story: Dict) -> Dict:
    """
    Format User Story data for output with 5 columns:
    1. Story ID
    2. Description
    3. Acceptance Criteria (formatted as bullet list)
    4. Potential Obstacles (formatted as bullet list)
    5. Priority
    """
    # Format acceptance criteria
    criteria = story.get('acceptance_criteria', [])
    if isinstance(criteria, list):
        criteria_text = '\n'.join([f"- {c}" for c in criteria])
    else:
        criteria_text = criteria
    
    # Format obstacles
    obstacles = story.get('potential_obstacles', [])
    if isinstance(obstacles, list):
        obstacles_text = '\n'.join([f"- {o}" for o in obstacles])
    else:
        obstacles_text = obstacles
    
    return {
        'Story ID': story.get('story_id', ''),
        'Description': story.get('description', ''),
        'Acceptance Criteria': criteria_text,
        'Potential Obstacles': obstacles_text,
        'Priority': story.get('priority', 'Medium')
    }


def format_user_stories_as_markdown_table(stories: List[Dict]) -> str:
    """Format user stories as a markdown table"""
    if not stories:
        return "No user stories generated."
    
    # Header
    table = "| Story ID | Description | Acceptance Criteria | Potential Obstacles | Priority |\n"
    table += "|----------|-------------|--------------------|--------------------|----------|\n"
    
    # Rows
    for story in stories:
        formatted = format_user_story_for_output(story)
        
        # Escape pipe characters and format for single line
        story_id = formatted['Story ID'].replace('|', '\\|')
        description = formatted['Description'].replace('|', '\\|').replace('\n', ' ')
        criteria = formatted['Acceptance Criteria'].replace('|', '\\|').replace('\n', '<br>')
        obstacles = formatted['Potential Obstacles'].replace('|', '\\|').replace('\n', '<br>')
        priority = formatted['Priority'].replace('|', '\\|')
        
        table += f"| {story_id} | {description} | {criteria} | {obstacles} | {priority} |\n"
    
    return table
