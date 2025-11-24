import re
import markdown
from bs4 import BeautifulSoup
obstacle_patterns = [
    r'(\*\*Potential obstacle\*\*): (.*?)',
    r'\*\*Potential Obstacles:\*\*: (.*)',
    r'\*\*Potential Obstacles:\*\*: (.*)',
    r'(\*\*Potential Obstacles:\*\*) (.*?)',
    r'(\*\*Potential Obstacles:\*\*)(.*?)',
    r'(\*\*Potential Obstacles:\*\*)(.*?)',
    r'(\*\*Potential Obstacles:\*\*) (.*?)',
    r'- Obstacle: (.*?)',
    r'(- \*\*Potential obstacle\*\*): (.*?)',
    r'(- \*\*obstacle\*\*): (.*?)',
    r'(- \*\*Obstacle:\*\*): (.*?)',
    r'(- \*\*obstacles\*\*): (.*?)',
    r'(- \*\*Obstacles:\*\*): (.*?)',
    r'(- Potential obstacle\*\*): (.*?)',
    r'(- Potential Obstacle:\*\*): (.*?)',
    r'(- Potential obstacles\*\*): (.*?)',
    r'(- Potential Obstacles:\*\*): (.*?)',
    r'(- obstacle\*\*): (.*?)',
    r'(- Obstacle:\*\*): (.*?)',
    r'(- obstacles\*\*): (.*?)',
    r'(- Obstacles:\*\*): (.*?)',
    r'(\*\*obstacle\*\*): (.*?)',
    r'(\*\*Obstacle:\*\*): (.*?)',
    r'(\*\*obstacles\*\*): (.*?)',
    r'(\*\*Obstacles:\*\*): (.*?)',
]

acceptance_criteria_patterns = [
    r'(\*\*The acceptance criteria\*\* include )(.*?)',
    r'(- \*\*Acceptance Criteria\*\*: )(.*?)',
    r'(\*\*Acceptance Criteria\*\*: )(.*?)',
    r'(\*\*Acceptance Criteria:\*\*): (.*?)',
    r'Acceptance Criteria:(.*?)',
    r'(- Acceptance criteria: )(.*?)',
    r'(- \*Acceptance Criteria\*: )(.*?)',
    r'Acceptance Criteria: (.*?)',
    r'(- Acceptance Criteria: )(.*)',
]

benefit_patterns = [
    r'\*\*Benefit\*\*: (.*)',
    r'\*\*Benefit:\*\* (.*)',
    r'-\*\*Benefit:\*\* (.*)',
    r'-\*\*Benefit:\*\*: (.*)',
    r'\*\*Benefit:\*\*(.*)',
    r'(\*\*Benefit after completion:\*\* )(.*?)',
    r'(\*\*Benefit after Completion:\*\*): (.*?)',
    r'(\*\*The benefit after completion\*\* is )(.*?)',
    r'(Benefit|Benefits):(.*?)',
    r'(- \*Benefit\*: )(.*?)',
    r'(\*\*Benefit after completion\*\*): (.*?)',
    r'Benefit: (.*?)',
    r'(- Benefit: )(.*)',
    r'(\*\*Benefit after Completion:\*\* )(.*?)',
    r'\*\*Benefits After Completion\*\*: (.*)',
]

def find_match(patterns, text):
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            start_index = match.end()
            next_pattern_start_index = find_next_pattern_start_index(patterns, text, start_index)
            return text[start_index:next_pattern_start_index].strip()
    return None

def find_next_pattern_start_index(patterns, text, start_index):
    indices = []
    for pattern in patterns:
        match = re.search(pattern, text[start_index:])
        if match:
            indices.append(match.start() + start_index)
    if indices:
        return min(indices)
    else:
        return len(text)

def markdown_to_dict(markdown_text):
    # Split the text into lines for processing
    lines = markdown_text.split('\n')
    output = []
    current_heading = "No Heading"
    section_text = ""
    serialno = 1

    for line in lines:
        # Check if the line is a heading
        if re.match(r'#{1,3} ', line):
            # If there's an ongoing section, save it before starting a new heading
            if section_text:
                output.append({'serialno': serialno, 'heading': current_heading, 'section': section_text.strip()})
                serialno += 1
                section_text = ""
            current_heading = line
        else:
            # Accumulate lines into a section
            section_text += line + '\n'

    # Add the last section if it exists
    if section_text:
        output.append({'serialno': serialno, 'heading': current_heading, 'section': section_text.strip()})

    return output


def mapping_header_para(html_str):
    soup = BeautifulSoup(html_str, 'lxml')
    main_list = []
    i = 0
    for header in soup.find_all(['h1', 'h2', 'h3']):
        paragraph_dict = {}
        i += 1
        paragraph_dict['serialno'] = i
        paragraph_dict['heading'] = header.get_text() + '\n'
        str1 = ''
        if header.name == 'h1':
            paragraph_dict['display'] = 'false'
        for elem in header.next_siblings:
            if elem.name and elem.name.startswith('h'):
                break
            if elem.name == 'p':
                for anchor in elem.find_all('code'):
                    str1 += '```' + anchor.get_text() + "\n" + '```' + '\n'
                # Remove code text from paragraph text to avoid duplication
                cleaned_paragraph = ''.join(str(child) for child in elem.children if child.name != 'code')
                str1 += BeautifulSoup(cleaned_paragraph, 'lxml').get_text() + '\n'
            elif elem.name in ['ol', 'ul']:
                str1 += elem.get_text() + '\n'
            paragraph_dict['section'] = str1
        main_list.append(paragraph_dict)
    return main_list
