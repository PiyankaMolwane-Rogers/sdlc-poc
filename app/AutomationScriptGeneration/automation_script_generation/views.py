
from app.ModelAdapter.azure.views import azure_adapter_view
# from app.ModelAdapter.gemini.views import gemini_adapter_view
# from app.ModelAdapter.llama.views import llama_adapter_view
from app.utils import json_response


def automation_script_generation_view(automation_lang,llm_model,testcase,config):
    # =================== automation_script_generation_view ===================
    final_response = []
    
    # Ensure testcase is a list
    if not isinstance(testcase, list):
        testcase = [testcase] if testcase else []
    
    for casetest in testcase:
        try:
            # Build prompt with safe config access
            prompt1 = config.get("PROMPT1", "Generate automation script for ")
            prompt2 = config.get("PROMPT2", " using the following test case: ")
            
            # Handle different testcase formats
            if isinstance(casetest, dict):
                description = casetest.get('description', str(casetest))
            else:
                description = str(casetest)
                
            prompt = prompt1 + automation_lang + prompt2 + description
            input_text = prompt
            
            # Use Azure only
            response = azure_adapter_view(input_text)
            
            if response is not None:
                print("response", response)
                try:
                    lines = response.split("\n")
                    title = lines[0].strip() if lines else "Automation Script"
                    description = "\n".join(lines[1:]).strip() if len(lines) > 1 else response

                    # Handle different testcase formats
                    if isinstance(casetest, dict):
                        case_id = casetest.get('id', 0)
                        case_subject = casetest.get('subject', 'Automation Script')
                    else:
                        case_id = 0
                        case_subject = 'Automation Script'

                    test_case_dict = {
                        "User Story Id": case_id,
                        "User Story": case_subject,
                        "subject": title,
                        "description": description
                    }
                    print("test_case_dict", test_case_dict)
                    final_response.append(test_case_dict)
                except Exception as e:
                    print(f"Error processing response: {e}")
                    # Add fallback response
                    final_response.append({
                        "User Story Id": 0,
                        "User Story": "Error",
                        "subject": "Error Processing",
                        "description": f"Error: {str(e)}"
                    })
        except Exception as e:
            print(f"Error processing test case: {e}")
            continue
            
    # Ensure we have at least one response
    if not final_response:
        final_response.append({
            "User Story Id": 0,
            "User Story": "No Results",
            "subject": "No Automation Script Generated",
            "description": "No automation script could be generated from the provided test case."
        })
                 
    output_json = {
        "output_response": {
            "automation_script_generation": final_response,
            }
        }  
    return output_json    
