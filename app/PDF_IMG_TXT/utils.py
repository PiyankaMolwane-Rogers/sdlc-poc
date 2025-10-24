import io
import os
from PIL import Image
from hashlib import md5
import fitz  # PyMuPDF
import re
from difflib import SequenceMatcher

def extract_headings(doc):
    headings = []

    for page in doc:
        blocks = page.get_text("dict")["blocks"]
        for block in blocks:
            if block['type'] == 0:  # this means the block contains text
                for line in block["lines"]:
                    for span in line["spans"]:
                        if span['size'] > 12:  # assuming that any text with a font size larger than 12 is a heading
                            headings.append(span['text'])

    return headings

def find_best_heading_match(target_heading, available_headings, threshold=0.4):
    """Find the best matching heading using fuzzy matching"""
    if not available_headings:
        return None, [], "No headings found in document"
    
    # Exact match first
    if target_heading in available_headings:
        return target_heading, [], "Exact match found"
    
    # Calculate similarity scores
    matches = []
    target_lower = target_heading.lower().strip()
    
    for heading in available_headings:
        heading_lower = heading.lower().strip()
        
        # Calculate similarity ratio
        similarity = SequenceMatcher(None, target_lower, heading_lower).ratio()
        
        # Check for keyword matches
        target_words = set(target_lower.split())
        heading_words = set(heading_lower.split())
        common_words = target_words.intersection(heading_words)
        keyword_score = len(common_words) / max(len(target_words), 1)
        
        # Combined score (weighted)
        combined_score = (similarity * 0.7) + (keyword_score * 0.3)
        
        matches.append({
            'heading': heading,
            'similarity': similarity,
            'keyword_score': keyword_score,
            'combined_score': combined_score
        })
    
    # Sort by combined score
    matches.sort(key=lambda x: x['combined_score'], reverse=True)
    
    # Get best match
    best_match = matches[0]
    
    # Get top 3 suggestions
    suggestions = [m['heading'] for m in matches[:3] if m['combined_score'] > 0.1]
    
    if best_match['combined_score'] >= threshold:
        return best_match['heading'], suggestions, f"Best match found (score: {best_match['combined_score']:.2f})"
    else:
        return None, suggestions, f"No good match found. Best score: {best_match['combined_score']:.2f}"

def extract_paragraphs_and_images(pdf_path, target_heading):
    try:
        # Security validation
        if not pdf_path or not os.path.exists(pdf_path):
            raise ValueError(f"PDF file not found: {pdf_path}")
        if not target_heading or len(target_heading) > 1000:
            raise ValueError("Invalid target heading")
        
        print("Extracting paragraphs and images from the PDF...", pdf_path)
        
        # Handle very long target headings (likely instructions rather than actual headings)
        if len(target_heading) > 100:
            print(f"Target heading is very long ({len(target_heading)} chars), treating as instructions")
            # Create a shortened version for dictionary keys
            short_heading = target_heading[:50] + "..." if len(target_heading) > 50 else target_heading
            
            # Check file exists
            if not os.path.exists(pdf_path):
                print(f"PDF file not found: {pdf_path}")
                return {short_heading: {"paragraphs": f"Error: PDF file not found at {pdf_path}", "images": []}}
            
            # Try to open the PDF
            try:
                doc = fitz.open(pdf_path)
                print(f"PDF opened successfully with {len(doc)} pages")
                
                # Extract all text from the document
                all_text = ""
                for page in doc:
                    all_text += page.get_text() + "\n"
                
                # Return the text as paragraphs
                return {short_heading: {"paragraphs": all_text, "images": []}}
            except Exception as open_error:
                print(f"PDF open error: {type(open_error).__name__}")
                return {short_heading: {"paragraphs": "Unable to open PDF file.", "images": []}}
        
        # Normal processing for regular headings
        # Check if file exists
        if not os.path.exists(pdf_path):
            print(f"PDF file not found: {pdf_path}")
            return {target_heading: {"paragraphs": f"Error: PDF file not found at {pdf_path}", "images": []}}
        
        # Try to open the PDF
        try:
            doc = fitz.open(pdf_path)
            print(f"PDF opened successfully with {len(doc)} pages")
        except Exception as open_error:
            print(f"PDF open error: {type(open_error).__name__}")
            return {target_heading: {"paragraphs": "Unable to open PDF file.", "images": []}}
        
        data = {}
        current_heading = ""
        image_hashes = set()

        # Ensure the model_temp directory exists
        if not os.path.exists('app/model_temp'):
            os.makedirs('app/model_temp')
            
        # Extract all headings first
        try:
            headings = extract_headings(doc)
            print(f"Found {len(headings)} headings: {headings}")
            
            # Smart heading matching
            if target_heading not in headings:
                best_match, suggestions, match_info = find_best_heading_match(target_heading, headings)
                print(f"Heading match result: {match_info}")
                if suggestions:
                    print(f"Suggested headings: {suggestions[:3]}")
                
                if best_match:
                    print(f"Using best match: '{best_match}' instead of '{target_heading}'")
                    target_heading = best_match
                else:
                    # Return helpful error with suggestions
                    suggestion_text = f"\n\nAvailable headings: {headings}\n\nSuggested matches: {suggestions[:3]}" if suggestions else f"\n\nAvailable headings: {headings}"
                    return {target_heading: {"paragraphs": f"Heading '{target_heading}' not found in document.{suggestion_text}", "images": []}}
            
            # Check if the target heading is a special command
            if target_heading.lower().strip() == "provide requirements of the documents.":
                # Look for requirements-related headings
                req_headings = [h for h in headings if any(req in h.lower() for req in ["requirement", "req", "specification", "spec"])]
                if req_headings:
                    print(f"Found requirements headings: {req_headings}")
                    # Initialize data for all requirements headings
                    for h in req_headings:
                        data[h] = {"paragraphs": "", "images": []}
                    # Also keep the original target heading for compatibility
                    data[target_heading] = {"paragraphs": "Using requirements sections found in document", "images": []}
                else:
                    # If no requirements headings found, use all headings
                    print("No specific requirements headings found, using all content")
                    for h in headings:
                        data[h] = {"paragraphs": "", "images": []}
                    data[target_heading] = {"paragraphs": "No specific requirements sections found, analyzing all content", "images": []}
            # If target heading is in the list of headings, initialize it
            elif target_heading in headings:
                data[target_heading] = {"paragraphs": "", "images": []}
                current_heading = target_heading
        except Exception as heading_error:
            print(f"Heading extraction error: {type(heading_error).__name__}")
            # Continue without headings
            
        # If target heading not found in headings and it's not a special command, initialize it anyway
        if target_heading not in data:
            data[target_heading] = {"paragraphs": "", "images": []}
        
        # Process each page
        for page_index in range(len(doc)):
            try:
                # Extract the text from the page
                page = doc[page_index]
                text = page.get_text()
                
                # Get images from the page
                try:
                    image_list = page.get_images(full=True)
                except Exception as img_error:
                    print(f"Image extraction error on page {page_index}: {type(img_error).__name__}")
                    image_list = []
                
                # Split the text into lines and iterate over each line
                for line in text.split('\n'):
                    stripped_line = line.strip()
                    if not stripped_line:
                        continue
                    
                    # Check if this line matches any of our tracked headings
                    matched_heading = None
                    for heading in data.keys():
                        if heading != target_heading and stripped_line == heading:
                            current_heading = heading
                            matched_heading = heading
                            break
                    
                    # If we found a heading match, continue to next line
                    if matched_heading:
                        continue
                        
                    # Check if this line is the target heading
                    if stripped_line == target_heading:
                        current_heading = stripped_line
                    elif current_heading in data and current_heading != target_heading:
                        # We're under a tracked heading that's not the target heading
                        # Check if this is a new heading (e.g., REQ123 or another known heading)
                        if re.match(r'REQ\d+', stripped_line) or stripped_line in data:
                            current_heading = ""  # Reset current heading
                        else:
                            # Add this line to the paragraphs of the current heading
                            data[current_heading]["paragraphs"] += stripped_line + " "
                            
                            # Process images for this heading
                            for image_index, img in enumerate(image_list, start=1):
                                try:
                                    xref = img[0]
                                    base_image = doc.extract_image(xref)
                                    
                                    # Check if base_image is not None
                                    if base_image is not None:
                                        # Extract the image bytes
                                        img_bytes = base_image["image"]
                                        
                                        # Save the image to a file
                                        try:
                                            image = Image.open(io.BytesIO(img_bytes))
                                            
                                            # Only save images larger than 64x64
                                            if image.size[0] > 64 and image.size[1] > 64:
                                                # Calculate the hash of the image
                                                image_hash = md5(img_bytes).hexdigest()
                                                
                                                # Only save unique images
                                                if image_hash not in image_hashes:
                                                    image_path = f"app/model_temp/image{page_index + 1}_{image_index}.png"
                                                    
                                                    # Save the image
                                                    with open(image_path, "wb") as img_file:
                                                        image.save(img_file, "PNG")
                                                        
                                                    image_hashes.add(image_hash)

                                                    # Add the image to the list of images
                                                    print("Image_path : ", image_path)
                                                    data[current_heading]["images"].append(image_path)
                                        except Exception as pil_error:
                                            print(f"Error processing image: {pil_error}")
                                except Exception as extract_error:
                                    print(f"Error extracting image {image_index}: {extract_error}")
                    elif current_heading == target_heading:
                        # Check if this is a new heading (e.g., REQ123)
                        if re.match(r'REQ\d+', stripped_line):
                            current_heading = ""  # Reset current heading
                        else:
                            # Add this line to the paragraphs
                            data[current_heading]["paragraphs"] += stripped_line + " "
                            
                            # Process images for target heading
                            for image_index, img in enumerate(image_list, start=1):
                                try:
                                    xref = img[0]
                                    base_image = doc.extract_image(xref)
                                    
                                    # Check if base_image is not None
                                    if base_image is not None:
                                        # Extract the image bytes
                                        img_bytes = base_image["image"]
                                        
                                        # Save the image to a file
                                        try:
                                            image = Image.open(io.BytesIO(img_bytes))
                                            
                                            # Only save images larger than 64x64
                                            if image.size[0] > 64 and image.size[1] > 64:
                                                # Calculate the hash of the image
                                                image_hash = md5(img_bytes).hexdigest()
                                                
                                                # Only save unique images
                                                if image_hash not in image_hashes:
                                                    image_path = f"app/model_temp/image{page_index + 1}_{image_index}.png"
                                                    
                                                    # Save the image
                                                    with open(image_path, "wb") as img_file:
                                                        image.save(img_file, "PNG")
                                                        
                                                    image_hashes.add(image_hash)

                                                    # Add the image to the list of images
                                                    print("Image_path : ", image_path)
                                                    data[current_heading]["images"].append(image_path)
                                        except Exception as pil_error:
                                            print(f"Error processing image: {pil_error}")
                                except Exception as extract_error:
                                    print(f"Error extracting image {image_index}: {extract_error}")
            except Exception as page_error:
                print(f"Page processing error {page_index}: {type(page_error).__name__}")
                continue
        
        # If no content was found for the target heading, add a message
        if target_heading in data and not data[target_heading]["paragraphs"].strip():
            data[target_heading]["paragraphs"] = f"No content found under heading '{target_heading}'"
            
        return data
    except ValueError as e:
        print(f"Validation error: {e}")
        return {target_heading: {"paragraphs": str(e), "images": []}}
    except Exception as e:
        print(f"PDF processing error: {type(e).__name__}")
        return {target_heading: {"paragraphs": "Processing failed", "images": []}}


