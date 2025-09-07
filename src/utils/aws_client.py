#!/usr/bin/env python3
"""
AWS Client utilities for Amazon Bedrock Guardrails.
"""

import boto3
from typing import Optional


class AWSClient:
    """
    AWS client wrapper for Bedrock services.
    
    This class provides a centralized way to manage AWS clients
    for Bedrock and Bedrock Runtime services.
    """
    
    def __init__(self, profile_name: str = 'default', region: str = 'us-east-1'):
        """
        Initialize AWS clients.
        
        Args:
            profile_name: AWS profile name to use
            region: AWS region for services
        """
        self.profile_name = profile_name
        self.region = region
        
        # Create session with specified profile
        self.session = boto3.Session(profile_name=profile_name)
        
        # Initialize Bedrock clients
        self.bedrock = self.session.client('bedrock', region_name=region)
        self.bedrock_runtime = self.session.client('bedrock-runtime', region_name=region)
    
    def test_connection(self) -> bool:
        """
        Test connection to AWS Bedrock services.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            response = self.bedrock.list_foundation_models()
            model_count = len(response.get('modelSummaries', []))
            print(f"✅ Successfully connected to AWS Bedrock")
            print(f"Available models: {model_count}")
            return True
        except Exception as e:
            print(f"❌ Connection failed: {str(e)}")
            return False
    
    def list_guardrails(self) -> list:
        """
        List existing guardrails.
        
        Returns:
            List of guardrail summaries
        """
        try:
            response = self.bedrock.list_guardrails()
            return response.get('guardrails', [])
        except Exception as e:
            print(f"❌ Failed to list guardrails: {e}")
            return []
    
    def get_guardrail_details(self, guardrail_id: str) -> Optional[dict]:
        """
        Get detailed information about a specific guardrail.
        
        Args:
            guardrail_id: ID of the guardrail
            
        Returns:
            Guardrail details or None if not found
        """
        try:
            response = self.bedrock.get_guardrail(
                guardrailIdentifier=guardrail_id,
                guardrailVersion='DRAFT'
            )
            return response
        except Exception as e:
            print(f"❌ Failed to get guardrail details: {e}")
            return None
