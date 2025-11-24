# Code Generation API

## Overview
Generates production-ready code from requirements documents (PDF, DOCX, MD formats).

## Features
- **Multi-format Support**: PDF, DOCX, MD, TXT
- **Multiple Languages**: Python, Java, JavaScript, C#, etc.
- **Azure Integration**: Downloads files from Azure Blob Storage
- **Clean Code**: Follows best practices and SOLID principles
- **Error Handling**: Robust error handling and validation

## API Endpoint
```
POST /generate/code_generation
```

## Request Format
```json
{
  "tenantId": 1,
  "input_file": "azure://container/path/to/requirements.pdf",
  "programming_language": "Python"
}
```

### Supported Field Names
- `azure_blob_url` - Azure Blob Storage URL
- `s3_url` - Legacy S3 URL (for compatibility)
- `input_file` - Generic input file URL

### Supported File Formats
- `.pdf` - PDF documents
- `.docx`, `.doc` - Microsoft Word documents
- `.md`, `.markdown` - Markdown files
- `.txt` - Plain text files

### Supported Programming Languages
- Python (default)
- Java
- JavaScript/TypeScript
- C#
- Go
- Ruby
- PHP
- And more...

## Response Format
```json
{
  "output_response": {
    "generated_code": "# Generated Python code\n\nclass Example:\n    def __init__(self):\n        pass\n..."
  }
}
```

## Example Requests

### Python Code Generation
```json
{
  "tenantId": 1,
  "input_file": "azure://container/requirements.pdf",
  "programming_language": "Python"
}
```

### Java Code Generation
```json
{
  "tenantId": 1,
  "azure_blob_url": "https://storage.blob.core.windows.net/docs/spec.docx",
  "programming_language": "Java"
}
```

### JavaScript from Markdown
```json
{
  "tenantId": 1,
  "s3_url": "azure://container/api-spec.md",
  "programming_language": "JavaScript"
}
```

## File Structure
```
CODE_GENERATION/
├── code_generation.py    # Main API logic
├── prompt_config.py      # Prompts and system messages
├── utils.py              # File extraction utilities
└── README.md             # This file
```

## How It Works

1. **File Download**: Downloads file from Azure Blob Storage
2. **Content Extraction**: Extracts text based on file format
   - PDF: Uses PyPDF2
   - DOCX: Uses python-docx
   - MD: Direct text reading
3. **Code Generation**: Sends requirements to AI model
4. **Response**: Returns generated code in requested language

## Dependencies
- `PyPDF2` - PDF text extraction
- `python-docx` - DOCX text extraction
- `markdown` - Markdown processing
- `beautifulsoup4` - HTML parsing

## Error Handling
- 400: Missing required fields
- 500: File extraction or generation failed
- Automatic cleanup of temporary files

## Configuration
Prompts are defined in `prompt_config.py`:
- `code_generation_prompt` - Instructions for code generation
- `SYSTEM_MSG` - System message for AI model

## Integration
Follows the same pattern as:
- CODE_EXPLANATION
- CODE_SUMMARY
- CODE_MIGRATION

Uses ModelAdapter for AI calls (APIM integration).
