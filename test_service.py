#!/usr/bin/env python3
"""
Test script for PDF Content Retrieval Service
"""

import asyncio
import sys
from pathlib import Path

# Add the app directory to Python path
sys.path.append(str(Path(__file__).parent))

from services.bedrock_client import BedrockClient
from config import settings


async def test_bedrock_connection():
    """Test AWS Bedrock connection"""
    print("🔍 Testing AWS Bedrock connection...")
    
    try:
        client = BedrockClient()
        result = await client.test_connection()
        
        if result["status"] == "success":
            print("✅ Bedrock connection successful!")
            print(f"   Model: {result['model_id']}")
            print(f"   Region: {result['region']}")
            print(f"   Model Available: {result['model_available']}")
            print(f"   Available Models: {result['available_models_count']}")
            return True
        else:
            print("❌ Bedrock connection failed!")
            print(f"   Error: {result.get('error_message', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"❌ Bedrock test failed with exception: {str(e)}")
        return False


async def test_content_query():
    """Test content querying functionality"""
    print("\n🧠 Testing AI content querying...")
    
    sample_text = """
    This is a sample document about artificial intelligence.
    AI has been rapidly advancing in recent years.
    Key developments include natural language processing, computer vision, and machine learning.
    Companies are investing heavily in AI research and development.
    The future of AI looks promising with applications in healthcare, finance, and education.
    """
    
    sample_prompt = "What are the main topics discussed in this document?"
    
    try:
        client = BedrockClient()
        response = await client.query_content(sample_text, sample_prompt)
        
        if response and not response.startswith("Error:"):
            print("✅ Content querying successful!")
            print(f"   Prompt: {sample_prompt}")
            print(f"   Response: {response[:200]}...")
            return True
        else:
            print("❌ Content querying failed!")
            print(f"   Response: {response}")
            return False
            
    except Exception as e:
        print(f"❌ Content query test failed with exception: {str(e)}")
        return False


def test_configuration():
    """Test configuration settings"""
    print("\n⚙️  Testing configuration...")
    
    required_settings = [
        "aws_region",
        "bedrock_model_id",
        "app_name"
    ]
    
    missing_settings = []
    
    for setting in required_settings:
        if not hasattr(settings, setting) or not getattr(settings, setting):
            missing_settings.append(setting)
    
    if missing_settings:
        print("❌ Configuration incomplete!")
        print(f"   Missing: {', '.join(missing_settings)}")
        return False
    else:
        print("✅ Configuration looks good!")
        print(f"   AWS Region: {settings.aws_region}")
        print(f"   Model ID: {settings.bedrock_model_id}")
        print(f"   App Name: {settings.app_name}")
        return True


async def main():
    """Run all tests"""
    print("🚀 PDF Content Retrieval Service Test Suite")
    print("=" * 50)
    
    tests = [
        ("Configuration", test_configuration),
        ("Bedrock Connection", test_bedrock_connection),
        ("Content Querying", test_content_query),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n📋 Running {test_name} test...")
        
        if asyncio.iscoroutinefunction(test_func):
            result = await test_func()
        else:
            result = test_func()
            
        results.append((test_name, result))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nResults: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("🎉 All tests passed! Service is ready for use.")
        return 0
    else:
        print("⚠️  Some tests failed. Please check configuration and AWS setup.")
        return 1


if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n🛑 Tests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Test suite failed with error: {str(e)}")
        sys.exit(1)
