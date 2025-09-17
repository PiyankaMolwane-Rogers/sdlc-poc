# Utils package

def json_response(success, status_code, data):
    """Create JSON response"""
    from flask import jsonify
    response = jsonify({
        "success": success,
        "data": data
    })
    response.status_code = status_code
    return response

def json_message_response(success, status_code, message):
    """Create JSON message response"""
    from flask import jsonify
    response = jsonify({
        "success": success,
        "message": message
    })
    response.status_code = status_code
    return response

def extract_paragraph_based_on_heading(text, heading):
    """Extract paragraph based on heading"""
    if not text or not heading:
        return text
    
    lines = text.split('\n')
    result = []
    found_heading = False
    
    for line in lines:
        if heading.lower() in line.lower():
            found_heading = True
        if found_heading:
            result.append(line)
    
    return '\n'.join(result) if result else text