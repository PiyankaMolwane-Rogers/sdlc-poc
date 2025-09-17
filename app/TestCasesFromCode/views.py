from app.utils import json_response
from app.ModelAdapter.azure.views import azure_adapter_view, generate_mock_test_cases
import re
import ast
import json

# Complex analysis functions removed - using simple implementation

# Complex prompt generation removed - using simple implementation

def test_case_from_codes(input_text, model, config):
    """Enterprise test case generation with your exact fields"""
    from .enterprise_simple import enterprise_simple_test_case_from_codes
    return enterprise_simple_test_case_from_codes(input_text, model, config)

# Legacy functions removed - using simple implementation

# Complex mock generation removed - using simple implementation

# Complex fallback generation removed - using simple implementation