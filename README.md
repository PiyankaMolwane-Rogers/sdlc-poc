# Management AI SDLC

AI-powered Software Development Life Cycle management tool for automated test case generation, document processing, and code analysis.

## Features

- **Test Case Generation**: Generate test cases from HLD documents and user stories
- **Document Processing**: Support for PDF, Excel, Word documents
- **Azure Integration**: Azure OpenAI and Blob Storage integration
- **Multi-format Support**: Process various document formats
- **Optimized Processing**: Light mode for large documents with timeout handling

## Quick Start

### Using Docker

1. Clone the repository:
```bash
git clone <your-repo-url>
cd mgmt-ai-sdlc
```

2. Copy environment file:
```bash
cp .env.example .env
```

3. Edit `.env` with your Azure credentials

4. Build and run with Docker Compose:
```bash
docker-compose up --build
```

**Alternative Docker commands:**
```bash
# Build image
docker build -t mgmt-ai-sdlc .

# Run with environment file
docker run -p 5005:5005 --env-file .env mgmt-ai-sdlc

# Run with individual environment variables
docker run -p 5005:5005 \
  -e AZURE_OPENAI_API_KEY=your_key \
  -e AZURE_OPENAI_API_BASE=your_endpoint \
  -e AZURE_STORAGE_ACCOUNT_KEY=your_storage_key \
  mgmt-ai-sdlc
```

### Local Development

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your credentials
```

3. Run the server:
```bash
python server.py
```

## Configuration

Required environment variables:
- `AZURE_OPENAI_API_KEY`: Azure OpenAI API key
- `AZURE_OPENAI_API_BASE`: Azure OpenAI endpoint
- `AZURE_STORAGE_ACCOUNT_KEY`: Azure Blob Storage key
- `AZURE_STORAGE_ACCOUNT_NAME`: Storage account name

See `.env.example` for all configuration options.

## API Endpoints

- `/test-case-generation`: Generate test cases from documents
- `/test-scenario-generation`: Generate test scenarios
- `/pdf-processing`: Process PDF documents

## Architecture

- **Flask**: Web framework
- **Azure OpenAI**: LLM processing
- **Azure Blob Storage**: File storage
- **PyMuPDF**: PDF processing
- **Pandas**: Excel/CSV processing

## Security Notes

- Never commit `.env` files
- Use environment variables for all secrets
- Azure credentials are required for full functionality

## License

Private project - All rights reserved