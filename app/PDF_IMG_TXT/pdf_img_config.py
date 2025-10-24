from ..config import CONFIG
#  LLM Engine parameters --------------------------------------------------------
TEMP = 0.3
MAX_TOKENS = 16000
TOP_P = 0.95
FREQUENCY_PENALTY = 0
PRESENCE_PENALTY = 0

prompt_img = "Act as a Senior Technical Architect. Analyze this technical diagram in detail. Extract: 1) System components and their relationships, 2) Data flows and API interfaces, 3) Database schemas and entities, 4) Security boundaries, 5) Integration points, 6) Performance bottlenecks, 7) Architectural patterns. Provide specific technical insights and recommendations."
prompt_text = "Act as a Senior Technical Analyst. Perform comprehensive analysis of this technical document. Extract: 1) Specific API endpoints and methods, 2) Data models and schemas, 3) System components and dependencies, 4) Performance requirements and SLAs, 5) Security specifications, 6) Integration patterns, 7) Technical gaps and risks. Provide detailed technical assessment with actionable recommendations."
prompt_final = "Act as a Chief Technology Officer. Create a comprehensive technical analysis report with: 1) Executive Summary with key findings, 2) Detailed Technical Architecture Review, 3) API and System Component Analysis, 4) Performance and Scalability Assessment, 5) Security and Compliance Review, 6) Implementation Roadmap with priorities, 7) Risk Analysis and Mitigation Strategies, 8) Specific Actionable Recommendations. Focus on technical depth and business impact."
MODEL_TEMP_FOLDER = "model_temp"

Pdf_Img_txt_keys = CONFIG['Image_understanding_keys']
GPT4V_KEY = Pdf_Img_txt_keys['GPT4V_KEY']
GPT4V_ENDPOINT = Pdf_Img_txt_keys['GPT4V_ENDPOINT']