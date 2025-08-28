import json
import logging
from typing import Dict, Any, Optional

import boto3
from botocore.exceptions import ClientError, NoCredentialsError
from config import settings

logger = logging.getLogger(__name__)


class BedrockClient:
    """AWS Bedrock client for Claude 3.5 Sonnet integration"""
    
    def __init__(self):
        self.region = settings.aws_region
        self.model_id = settings.bedrock_model_id
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize the Bedrock client"""
        try:
            session = boto3.Session(
                aws_access_key_id=settings.aws_access_key_id or None,
                aws_secret_access_key=settings.aws_secret_access_key or None,
                region_name=self.region
            )
            
            self.client = session.client(
                service_name='bedrock-runtime',
                region_name=self.region
            )
            
            logger.info(f"Bedrock client initialized for region: {self.region}")
            
        except NoCredentialsError:
            logger.error("AWS credentials not found. Please configure AWS credentials.")
            raise Exception("AWS credentials not configured")
        except Exception as e:
            logger.error(f"Error initializing Bedrock client: {str(e)}")
            raise Exception(f"Failed to initialize Bedrock client: {str(e)}")
    
    async def query_content(self, pdf_text: str, user_prompt: str) -> str:
        """
        Query PDF content using Claude 3.5 Sonnet via Bedrock
        """
        try:
            # Prepare the system message and user prompt
            system_message = """You are an AI assistant specialized in analyzing and extracting information from PDF documents. 
Your task is to carefully read through the provided PDF content and answer questions about it accurately and comprehensively.

Key guidelines:
1. Base your answers strictly on the content provided in the PDF
2. If information is not available in the PDF, clearly state that
3. Provide specific references to relevant sections when possible
4. Be concise but thorough in your responses
5. If asked to summarize, focus on the most important points
6. Maintain the context and meaning of the original content"""

            # Create the message structure for Claude 3.5 Sonnet
            messages = [
                {
                    "role": "user",
                    "content": f"""Here is the PDF content to analyze:

<pdf_content>
{pdf_text}
</pdf_content>

Now, please answer this question based on the PDF content above:

{user_prompt}"""
                }
            ]
            
            # Prepare the request body
            request_body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 4000,
                "system": system_message,
                "messages": messages,
                "temperature": 0.1,
                "top_p": 0.9
            }
            
            # Make the request to Bedrock
            response = self.client.invoke_model(
                modelId=self.model_id,
                contentType="application/json",
                accept="application/json",
                body=json.dumps(request_body)
            )
            
            # Parse the response
            response_body = json.loads(response['body'].read())
            
            if 'content' in response_body and response_body['content']:
                return response_body['content'][0]['text']
            else:
                logger.error(f"Unexpected response format: {response_body}")
                return "Error: Received unexpected response format from AI service"
                
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            
            logger.error(f"Bedrock ClientError [{error_code}]: {error_message}")
            
            if error_code == 'ValidationException':
                return "Error: Invalid request format or parameters"
            elif error_code == 'AccessDeniedException':
                return "Error: Access denied. Please check your AWS permissions for Bedrock"
            elif error_code == 'ThrottlingException':
                return "Error: Request was throttled. Please try again later"
            else:
                return f"Error: AWS Bedrock error - {error_message}"
                
        except Exception as e:
            logger.error(f"Unexpected error querying Bedrock: {str(e)}")
            return f"Error: Failed to process request - {str(e)}"
    
    async def test_connection(self) -> Dict[str, Any]:
        """Test the Bedrock connection and model availability"""
        try:
            # Try to list available models to test connection
            bedrock_client = boto3.client(
                'bedrock',
                region_name=self.region,
                aws_access_key_id=settings.aws_access_key_id or None,
                aws_secret_access_key=settings.aws_secret_access_key or None
            )
            
            response = bedrock_client.list_foundation_models()
            
            # Check if our model is available
            model_available = any(
                model['modelId'] == self.model_id 
                for model in response.get('modelSummaries', [])
            )
            
            return {
                "status": "success",
                "model_available": model_available,
                "model_id": self.model_id,
                "region": self.region,
                "available_models_count": len(response.get('modelSummaries', []))
            }
            
        except ClientError as e:
            return {
                "status": "error",
                "error_code": e.response['Error']['Code'],
                "error_message": e.response['Error']['Message']
            }
        except Exception as e:
            return {
                "status": "error",
                "error_message": str(e)
            }
    
    def get_model_info(self) -> Dict[str, str]:
        """Get information about the current model configuration"""
        return {
            "model_id": self.model_id,
            "region": self.region,
            "service": "bedrock-runtime"
        }
