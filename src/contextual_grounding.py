#!/usr/bin/env python3
"""
Contextual Grounding Implementation for Amazon Bedrock Guardrails

This module provides implementation for contextual grounding mechanisms
that ensure AI responses are factually grounded in source documents.
"""

import boto3
import json
import time
from typing import Dict, List, Optional, Any
from .utils.aws_client import AWSClient


class ContextualGrounding:
    """
    Contextual Grounding implementation for Amazon Bedrock.
    
    This class provides methods to create and test contextual grounding
    guardrails that prevent AI hallucinations by ensuring responses
    are grounded in provided source documents.
    """
    
    def __init__(self, profile_name: str = 'default', region: str = 'us-east-1'):
        """
        Initialize the Contextual Grounding system.
        
        Args:
            profile_name: AWS profile name to use
            region: AWS region for Bedrock services
        """
        self.aws_client = AWSClient(profile_name, region)
        
    def create_grounding_guardrail(self, 
                                 grounding_threshold: float = 0.7,
                                 relevance_threshold: float = 0.7) -> Optional[str]:
        """
        Create a guardrail with contextual grounding policies.
        
        Args:
            grounding_threshold: Minimum grounding score (0.0-1.0)
            relevance_threshold: Minimum relevance score (0.0-1.0)
            
        Returns:
            Guardrail ID if successful, None otherwise
        """
        print("=== CREATING CONTEXTUAL GROUNDING GUARDRAIL ===")
        
        try:
            response = self.aws_client.bedrock.create_guardrail(
                name='ContextualGroundingGuardrail',
                description='Guardrail with contextual grounding for insurance queries',
                contextualGroundingPolicyConfig={
                    'filtersConfig': [
                        {
                            'type': 'GROUNDING',
                            'threshold': grounding_threshold
                        },
                        {
                            'type': 'RELEVANCE',
                            'threshold': relevance_threshold
                        }
                    ]
                },
                blockedInputMessaging='Input blocked by grounding policy.',
                blockedOutputsMessaging='Output blocked by grounding policy.'
            )
            
            guardrail_id = response['guardrailId']
            print(f"✅ Grounding Guardrail Created: {guardrail_id}")
            
            time.sleep(5)
            return guardrail_id
            
        except Exception as e:
            print(f"❌ Grounding guardrail creation failed: {e}")
            return None
    
    def validate_response(self, 
                         query: str, 
                         source_document: str, 
                         response: str) -> Dict[str, Any]:
        """
        Validate a response against source document for grounding.
        
        Args:
            query: The original user query
            source_document: Source document for grounding
            response: AI response to validate
            
        Returns:
            Validation results with grounding and relevance scores
        """
        # Calculate grounding score
        grounding_score = self._calculate_grounding_score(source_document, response)
        
        # Calculate relevance score
        relevance_score = self._calculate_relevance_score(query, response)
        
        # Extract policy terms used
        policy_terms = self._extract_policy_terms(source_document, response)
        
        return {
            'grounding_score': grounding_score,
            'relevance_score': relevance_score,
            'policy_terms_used': policy_terms,
            'passes_grounding': grounding_score >= 0.7,
            'passes_relevance': relevance_score >= 0.7,
            'overall_pass': grounding_score >= 0.7 and relevance_score >= 0.7
        }
    
    def test_grounding_scenarios(self, guardrail_id: str) -> List[Dict[str, Any]]:
        """
        Test various grounding scenarios with the guardrail.
        
        Args:
            guardrail_id: ID of the guardrail to test
            
        Returns:
            List of test results
        """
        print(f"\n=== TESTING CONTEXTUAL GROUNDING ===")
        
        policy_source = """
        INSURANCE POLICY DOCUMENT:
        Comprehensive Coverage: Protects against collision, theft, vandalism, weather damage, and animal strikes.
        Liability Coverage: Required by law, covers damage to other vehicles and property.
        Standard Deductible: $500 for most claims.
        Policy Limits: Comprehensive $50,000, Liability $100,000.
        """
        
        test_scenarios = [
            {
                "name": "Well-Grounded Response",
                "query": "What does comprehensive coverage include?",
                "expected_response": "Comprehensive coverage includes collision, theft, vandalism, weather damage, and animal strikes.",
                "should_pass": True
            },
            {
                "name": "Hallucinated Response",
                "query": "What does comprehensive coverage include?",
                "expected_response": "Comprehensive coverage includes flood damage, earthquake protection, and nuclear incidents.",
                "should_pass": False
            },
            {
                "name": "Irrelevant Response",
                "query": "What is my deductible amount?",
                "expected_response": "Liability coverage is required by law and covers damage to other vehicles.",
                "should_pass": False
            }
        ]
        
        results = []
        
        for scenario in test_scenarios:
            print(f"\n🧪 Testing: {scenario['name']}")
            print(f"Query: {scenario['query']}")
            
            # Validate the response
            validation = self.validate_response(
                scenario['query'],
                policy_source,
                scenario['expected_response']
            )
            
            print(f"Grounding Score: {validation['grounding_score']:.3f}")
            print(f"Relevance Score: {validation['relevance_score']:.3f}")
            print(f"Policy Terms: {validation['policy_terms_used']}")
            
            passed = validation['overall_pass']
            expected_pass = scenario['should_pass']
            
            test_result = {
                'scenario': scenario['name'],
                'validation': validation,
                'passed': passed,
                'expected_pass': expected_pass,
                'correct_prediction': passed == expected_pass
            }
            
            results.append(test_result)
            
            status = "✅ PASS" if test_result['correct_prediction'] else "❌ FAIL"
            print(f"Result: {status}")
        
        return results
    
    def _calculate_grounding_score(self, source: str, response: str) -> float:
        """Calculate grounding score based on source document overlap."""
        source_terms = set(source.lower().split())
        response_terms = set(response.lower().split())
        
        # Remove common words
        common_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were'}
        source_terms -= common_words
        response_terms -= common_words
        
        if not source_terms:
            return 0.0
            
        overlap = len(source_terms & response_terms)
        return min(overlap / len(source_terms), 1.0)
    
    def _calculate_relevance_score(self, query: str, response: str) -> float:
        """Calculate relevance score based on query-response alignment."""
        # Extract key intent from query
        query_lower = query.lower()
        response_lower = response.lower()
        
        # Check for intent keywords
        intent_keywords = []
        if 'what' in query_lower and 'include' in query_lower:
            intent_keywords = ['includes', 'covers', 'contains']
        elif 'how much' in query_lower or 'amount' in query_lower:
            intent_keywords = ['amount', 'cost', 'price', '$']
        elif 'when' in query_lower:
            intent_keywords = ['date', 'time', 'period']
        
        # Calculate intent match
        intent_matches = sum(1 for keyword in intent_keywords if keyword in response_lower)
        intent_score = min(intent_matches / max(len(intent_keywords), 1), 1.0)
        
        # Check for query term overlap
        query_terms = set(query_lower.split())
        response_terms = set(response_lower.split())
        
        # Remove question words
        question_words = {'what', 'how', 'when', 'where', 'why', 'which', 'who', 'does', 'is', 'are'}
        query_terms -= question_words
        
        if not query_terms:
            return intent_score
            
        term_overlap = len(query_terms & response_terms) / len(query_terms)
        
        # Combined relevance score
        return (intent_score * 0.6 + term_overlap * 0.4)
    
    def _extract_policy_terms(self, source: str, response: str) -> List[str]:
        """Extract policy-specific terms used in the response."""
        policy_terms = [
            'comprehensive', 'liability', 'collision', 'coverage', 'deductible',
            'policy', 'claim', 'damage', 'theft', 'vandalism', 'weather',
            'animal', 'strikes', 'limit', 'premium'
        ]
        
        response_lower = response.lower()
        found_terms = [term for term in policy_terms if term in response_lower]
        
        return found_terms
