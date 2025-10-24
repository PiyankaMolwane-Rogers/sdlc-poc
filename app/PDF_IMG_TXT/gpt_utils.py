import os
import requests
import base64
import time
from PIL import Image
from app.config import CONFIG
import openai
from app.PDF_IMG_TXT import pdf_img_config as config

PDF_IMG_TXT_keys = CONFIG['Image_understanding_keys']
GPT4V_KEY = PDF_IMG_TXT_keys['GPT4V_KEY']
GPT4V_ENDPOINT = PDF_IMG_TXT_keys['GPT4V_ENDPOINT']

def get_text_summary(prompt, doc_content, prompt_config):
    print("Making the Azure GPT call...")
    
    if not prompt or len(prompt.strip()) == 0:
        prompt = "Analyze the following text:"
    if not doc_content or len(doc_content.strip()) == 0:
        return "No content to analyze."
    
    if len(prompt) > 10000:
        prompt = prompt[:10000] + "...[truncated]"
    if len(doc_content) > 100000:
        doc_content = doc_content[:100000] + "...[truncated]"
    
    print("doc_content length: ", len(doc_content))
    print(f"prompt_config type: {type(prompt_config)}")
    print(f"prompt_config keys: {list(prompt_config.keys()) if isinstance(prompt_config, dict) else 'Not a dict'}") 
    
    required_keys = {
        "SYSTEM_MSG": "You are a helpful assistant that analyzes documents.",
        "TEMP": 0.7,
        "MAX_TOKENS": 10000,
        "TOP_P": 0.95,
        "FREQUENCY_PENALTY": 0,
        "PRESENCE_PENALTY": 0
    }
    
    for key, default_value in required_keys.items():
        if key not in prompt_config or prompt_config[key] is None:
            print(f"Setting default for missing config key: {key}")
            prompt_config[key] = default_value
    
    try:
        from app.ModelAdapter.azure.views import azure_adapter_view
        
        # Use the working APIM adapter
        result = azure_adapter_view(
            prompt + " " + doc_content,
            prompt_config["TEMP"],
            prompt_config["MAX_TOKENS"],
            prompt_config["TOP_P"],
            prompt_config["FREQUENCY_PENALTY"],
            prompt_config["PRESENCE_PENALTY"],
            prompt_config["SYSTEM_MSG"]
        )
        
        print("API call successful via APIM adapter")
        return result
            
    except Exception as e:
        print(f"API error: {type(e).__name__} - {str(e)}")
        return "Error: Unable to process text. Please try again."

def gpt4o_main(prompt, image_path, prompt_config):
    encoded_image = base64.b64encode(open(image_path, 'rb').read()).decode('ascii')
    print("Making the Azure Vision API call...")
    
    # Use Azure Vision API
    headers = {
        "Content-Type": "application/json",
        "api-key": GPT4V_KEY,
    }

    payload = {
        "messages": [
            {
                "role": "system",
                "content": [
                    {
                        "type": "text",
                        "text": prompt_config["SYSTEM_MSG"]
                    }
                ]
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{encoded_image}"
                        }
                    },
                    {
                        "type": "text",
                        "text": prompt
                    }
                ]
            }
        ],
        "temperature": prompt_config["TEMP"],
        "top_p": prompt_config["TOP_P"],
        "max_tokens": prompt_config["MAX_TOKENS"]
    }
    
    retries = 0
    while retries < 3:
        try:
            response = requests.post(GPT4V_ENDPOINT, headers=headers, json=payload)
            response.raise_for_status()
            response_json = response.json()
            return response_json['choices'][0]['message']['content']
        except requests.RequestException as e:
            retries += 1
            print(f"Vision API request failed (attempt {retries}): {type(e).__name__}")
            if retries < 3:
                time.sleep(20)
            else:
                return "Error: Unable to analyze image. Please try again."