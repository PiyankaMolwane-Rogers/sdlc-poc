from app.PDF_IMG_TXT.utils import extract_paragraphs_and_images
from app.PDF_IMG_TXT.gpt_utils import get_text_summary, gpt4o_main
from app import config

import os
from flask import jsonify

def ensure_prompt_config(prompt_config):
    """Ensure the prompt_config has all required keys"""
    from app.PDF_IMG_TXT.pdf_img_config import TEMP, MAX_TOKENS, TOP_P, FREQUENCY_PENALTY, PRESENCE_PENALTY
    
    # Required keys with default values
    defaults = {
        "SYSTEM_MSG": "You are a helpful assistant that analyzes documents.",
        "TEMP": TEMP,
        "MAX_TOKENS": MAX_TOKENS,
        "TOP_P": TOP_P,
        "FREQUENCY_PENALTY": FREQUENCY_PENALTY,
        "PRESENCE_PENALTY": PRESENCE_PENALTY,
        "prompt_text": "Analyze the following text:",
        "prompt_img": "Describe what you see in this image:",
        "prompt_final": "Summarize the following analysis:"
    }
    
    # Ensure all required keys exist
    for key, default_value in defaults.items():
        if key not in prompt_config or prompt_config[key] is None:
            print(f"Adding missing config key: {key}")
            prompt_config[key] = default_value
    
    return prompt_config

def pdf_img_txt(pdf_path, target_heading, prompt_config):
    try:
        # Initialize empty prompt_config if None
        if prompt_config is None:
            prompt_config = {}
        print("target_heading : ", target_heading)
        
        # Ensure prompt_config has all required keys
        prompt_config = ensure_prompt_config(prompt_config)
        
        if not os.path.exists(config.MODEL_TEMP_FOLDER):
            os.makedirs(config.MODEL_TEMP_FOLDER)
            
        # Check if file exists
        if not os.path.exists(pdf_path):
            print(f"PDF file not found: {pdf_path}")
            response = {'generated_markdown': f"Error: PDF file not found at {pdf_path}"}
            return jsonify({"output_response": response})
            
        # Extract paragraphs and images
        try:
            data = extract_paragraphs_and_images(pdf_path, target_heading)
            print("Data : ", data)
        except Exception as extract_error:
            print(f"PDF extraction error: {type(extract_error).__name__}")
            response = {'generated_markdown': "Unable to extract content from PDF. Please check the file format and try again."}
            return jsonify({"output_response": response})
        
        # Check if any headings were found
        if not data:
            print(f"No headings found in PDF")
            response = {'generated_markdown': f"No headings found in PDF."}
            return jsonify({"output_response": response})
        
        # If target heading is 'provide requirements of the documents.' but not found directly,
        # we'll use any requirements-related headings we found
        if target_heading.lower().strip() == "provide requirements of the documents." and target_heading in data:
            # The special handling in extract_paragraphs_and_images has already set this up
            print(f"Using requirements headings from the document")
        elif target_heading not in data:
            print(f"Target heading '{target_heading}' not found in PDF")
            # Check if data contains actual content (fuzzy match worked)
            if data and any(len(info.get('paragraphs', '')) > 100 for info in data.values()):
                # Fuzzy matching worked and we have real content, continue processing
                print(f"Fuzzy matching provided content, continuing with analysis")
            else:
                # Check if data contains suggestion information
                if len(data) == 1 and target_heading in data:
                    # This means the utils function returned suggestion info
                    response = {'generated_markdown': data[target_heading]['paragraphs']}
                else:
                    response = {'generated_markdown': f"Target heading '{target_heading}' not found in PDF. Available headings: {list(data.keys())}"}
                return jsonify({"output_response": response})
        
        analysis = {}
        heading_number = 0
        out_h_str = ""
        
        for heading, info in data.items():
            analysis[heading] = {"text_analysis": [], "image_analysis": []}
            para_number = 0
            out_par = ""
            print("Heading : ", heading)
            
            # Process paragraphs
            if isinstance(info["paragraphs"], str):
                out_par = info["paragraphs"]
            elif isinstance(info["paragraphs"], list):
                for paragraph in info["paragraphs"]:
                    para_number = para_number + 1
                    out_par = out_par + paragraph
            else:
                print(f"Unexpected type for paragraphs: {type(info['paragraphs'])}")
                out_par = str(info["paragraphs"])
                    
            print("Reading Paragraph : ", out_par[:100] + "..." if len(out_par) > 100 else out_par)
            
            # Skip empty paragraphs
            if not out_par.strip():
                print("Empty paragraph, skipping analysis")
                continue
                
            # Get text analysis
            try:
                 print("[LLM] Calling get_text_summary for paragraph analysis")
                 print("[LLM] Prompt:", prompt_config["prompt_text"])
                 print("[LLM] Input Text (first 200 chars):", out_par[:200])
                 print("[LLM] Config:", prompt_config)
                 text_analysis = get_text_summary(prompt_config["prompt_text"], out_par, prompt_config)
                 print("[LLM] Text output : ", text_analysis[:100] + "..." if text_analysis and len(text_analysis) > 100 else text_analysis)
                 out_h_str = out_h_str + "\n" + (text_analysis or "")
            except Exception as text_error:
                print(f"[LLM] Text analysis error: {type(text_error).__name__}: {text_error}")
                text_analysis = "Unable to analyze text content."
                out_h_str = out_h_str + "\n" + text_analysis
            
            # Process images
            image_num = 0   
            if "images" in info and info["images"] and len(info["images"]) > 0:
                for image in info["images"]:
                    try:
                        print("[LLM] Image_path : ", image)
                        if os.path.exists(image):
                            print("[LLM] Calling gpt4o_main for image analysis")
                            print("[LLM] Prompt:", prompt_config["prompt_img"])
                            print("[LLM] Image file:", image)
                            print("[LLM] Config:", prompt_config)
                            img_analysis = gpt4o_main(prompt_config["prompt_img"], image, prompt_config)
                            print("[LLM] Image output : ", img_analysis[:100] + "..." if img_analysis and len(img_analysis) > 100 else img_analysis)
                            image_num = image_num + 1
                            out_h_str = out_h_str + "\n" + (img_analysis or "")
                        else:
                            print(f"[LLM] Image file not found: {image}")
                    except Exception as img_error:
                        print(f"[LLM] Image analysis error: {type(img_error).__name__}: {img_error}")
                        img_analysis = "Unable to analyze image content."
                        out_h_str = out_h_str + "\n" + img_analysis
                        
            heading_number = heading_number + 1
            print("Analysis for heading complete")
        
        # If no content was analyzed, return an error
        if not out_h_str.strip():
            print("No content was analyzed")
            response = {'generated_markdown': "No content was found to analyze under the specified heading."}
            return jsonify({"output_response": response})
        
        # Final summary
        try:
            print("[LLM] Making Final Output Call")
            if "prompt_final" in prompt_config and prompt_config["prompt_final"]:
                print("[LLM] Prompt:", prompt_config["prompt_final"])
                print("[LLM] Input Text (first 200 chars):", out_h_str[:200])
                print("[LLM] Config:", prompt_config)
                str_out = get_text_summary(prompt_config["prompt_final"], out_h_str, prompt_config)
                print("[LLM] Final output generated")
                response = {'generated_markdown': str_out or out_h_str}
            else:
                print("[LLM] No prompt_final found in config, using raw output")
                response = {'generated_markdown': out_h_str}
        except Exception as final_error:
            print(f"[LLM] Final summary error: {type(final_error).__name__}: {final_error}")
            response = {'generated_markdown': out_h_str}
            
        return jsonify({"output_response": response})
        
    except Exception as e:
        print(f"PDF analysis error: {type(e).__name__}")
        response = {'generated_markdown': "Unable to complete PDF analysis. Please check the file and try again."}
        return jsonify({"output_response": response})
