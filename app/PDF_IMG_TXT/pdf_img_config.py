from ..config import CONFIG
#  LLM Engine parameters --------------------------------------------------------
TEMP = 0.7
MAX_TOKENS = 10000
TOP_P = 0.95
FREQUENCY_PENALTY = 0
PRESENCE_PENALTY = 0

prompt_img =  "Act like a vision expert and generate Test cases for the image provided with the context mentioned in the input requirement."
prompt_text = "Act like a business analyst and generate a Test cases for the text provided."
prompt_final = "Act like a business analyst and generate test cases from beginning for the given test cases(remove task assigned to, include test case from Test Case 1:)"
MODEL_TEMP_FOLDER = "model_temp"

Pdf_Img_txt_keys = CONFIG['Image_understanding_keys']
GPT4V_KEY = Pdf_Img_txt_keys['GPT4V_KEY']
GPT4V_ENDPOINT = Pdf_Img_txt_keys['GPT4V_ENDPOINT']