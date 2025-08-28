# PDF Content Retrieval Service

A powerful AI-driven service for extracting and querying content from PDF documents using AWS Bedrock and Claude 3.5 Sonnet.

## 🚀 Features

- **AI-Powered Analysis**: Uses Claude 3.5 Sonnet via AWS Bedrock for intelligent content understanding
- **Robust PDF Processing**: Extracts text from complex PDFs including tables and structured content
- **Web Interface**: Beautiful, responsive web interface for easy file uploads and queries
- **RESTful API**: Full REST API for programmatic access
- **Docker Ready**: Containerized for easy deployment to AWS EC2
- **Scalable Architecture**: Built with FastAPI for high performance
- **Secure**: Temporary file handling with automatic cleanup

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Web Interface │    │   FastAPI App    │    │   AWS Bedrock   │
│                 │───▶│                  │───▶│  Claude 3.5     │
│   File Upload   │    │  PDF Processor   │    │   Sonnet        │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │   PDF Libraries  │
                       │  pdfplumber +    │
                       │     PyPDF2       │
                       └──────────────────┘
```

## 📋 Prerequisites

- Docker and Docker Compose
- AWS Account with Bedrock access
- AWS IAM user with Bedrock permissions
- Claude 3.5 Sonnet model access in AWS Bedrock

## 🔧 Installation & Setup

### 1. Clone and Navigate

```bash
cd python/ai/content-retrieve-service
```

### 2. Configure Environment

Copy the environment template and configure your AWS credentials:

```bash
cp env.template .env
```

Edit `.env` file with your AWS credentials:

```bash
# AWS Configuration
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_aws_access_key_here
AWS_SECRET_ACCESS_KEY=your_aws_secret_key_here

# Bedrock Configuration  
BEDROCK_MODEL_ID=anthropic.claude-3-5-sonnet-20240620-v1:0
```

### 3. AWS Bedrock Setup

Ensure you have:
- AWS Bedrock service enabled in your region
- Access to Claude 3.5 Sonnet model
- Proper IAM permissions for Bedrock

Required IAM permissions:
```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "bedrock:InvokeModel",
                "bedrock:ListFoundationModels"
            ],
            "Resource": "*"
        }
    ]
}
```

### 4. Build and Run with Docker

```bash
# Build and start the service
docker-compose up --build

# Or run in background
docker-compose up -d --build
```

### 5. Access the Service

- **Web Interface**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## 🎯 Usage

### Web Interface

1. Open http://localhost:8000 in your browser
2. Upload a PDF file (max 10MB)
3. Enter your question/prompt
4. Click "Analyze PDF Content"
5. View the AI-generated response

### API Usage

#### Upload and Query PDF

```bash
curl -X POST "http://localhost:8000/upload-and-query" \
  -F "file=@document.pdf" \
  -F "prompt=Summarize the main findings"
```

#### Query Text Content Directly

```bash
curl -X POST "http://localhost:8000/query-content" \
  -F "text_content=Your text content here" \
  -F "prompt=What are the key points?"
```

### Example Prompts

- "Summarize the main points of this document"
- "Extract all Service Description"

## 📁 Project Structure

```
content-retrieve-service/
├── app.py                 # Main FastAPI application
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker configuration
├── docker-compose.yml    # Docker Compose setup
├── env.template          # Environment variables template
├── README.md             # This file
├── services/             # Business logic services
│   ├── __init__.py
│   ├── pdf_processor.py  # PDF text extraction
│   └── bedrock_client.py # AWS Bedrock integration
├── templates/            # HTML templates
│   └── index.html        # Web interface
├── static/               # Static files (CSS, JS)
├── uploads/              # Uploaded files (created at runtime)
└── logs/                 # Application logs (created at runtime)
```

## 🔧 Configuration Options

| Variable | Default | Description |
|----------|---------|-------------|
| `AWS_REGION` | us-east-1 | AWS region for Bedrock |
| `BEDROCK_MODEL_ID` | anthropic.claude-3-5-sonnet-20241022-v2:0 | Claude model ID |
| `MAX_FILE_SIZE` | 10485760 | Max upload size (10MB) |
| `DEBUG` | false | Enable debug mode |
| `LOG_LEVEL` | INFO | Logging level |

## 📊 API Endpoints

| Endpoint | Method | Description |
|----------|---------|-------------|
| `/` | GET | Web interface |
| `/health` | GET | Health check |
| `/upload-and-query` | POST | Upload PDF and query |
| `/query-content` | POST | Query text directly |
| `/api/docs` | GET | API documentation |
| `/docs` | GET | Interactive API docs |

## 🔍 Troubleshooting

### Common Issues

1. **AWS Credentials Error**:
   - Verify AWS credentials in `.env`
   - Check IAM permissions for Bedrock
   - Ensure correct AWS region

2. **PDF Processing Errors**:
   - Check file size (max 10MB)
   - Verify PDF is not password-protected
   - Ensure PDF contains extractable text

3. **Bedrock Access Denied**:
   - Request access to Claude 3.5 Sonnet in AWS Console
   - Verify model is available in your region
   - Check IAM permissions

### Logs

```bash
# View service logs
docker-compose logs -f pdf-content-retrieval

# View specific service logs
docker logs pdf-content-retrieval-service
```


