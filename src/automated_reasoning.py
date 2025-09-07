#!/usr/bin/env python3
"""
Automated Reasoning Implementation for Amazon Bedrock Guardrails

This module provides implementation for automated reasoning mechanisms
that validate AI responses against business logic and mathematical rules.
"""

import boto3
import json
import re
import time
from typing import Dict, List, Optional, Any
from .utils.aws_client import AWSClient


class AutomatedReasoning:
    """
    Automated Reasoning implementation for Amazon Bedrock.
    
    This class provides methods to create and test automated reasoning
    policies that validate AI responses against business rules and
    mathematical logic.
    """
    
    def __init__(self, profile_name: str = 'default', region: str = 'us-east-1'):
        """
        Initialize the Automated Reasoning system.
        
        Args:
            profile_name: AWS profile name to use
            region: AWS region for Bedrock services
        """
        self.aws_client = AWSClient(profile_name, region)
        
    def create_reasoning_policy(self) -> Optional[str]:
        """
        Create an automated reasoning policy with business rules.
        
        Returns:
            Policy ARN if successful, None otherwise
        """
        print("=== CREATING AUTOMATED REASONING POLICY ===")
        
        try:
            response = self.aws_client.bedrock.create_automated_reasoning_policy(
                name='InsuranceBusinessRulesPolicy',
                description='Automated reasoning for insurance claim calculations and business logic validation',
                policyDefinition={
                    'rules': [
                        {
                            'ruleId': 'deductible_calculation_rule',
                            'description': 'Validates that payout equals damage amount minus deductible',
                            'ruleType': 'MATHEMATICAL_VALIDATION',
                            'conditions': [
                                {
                                    'field': 'damage_amount',
                                    'operator': 'GREATER_THAN',
                                    'value': 0
                                },
                                {
                                    'field': 'deductible',
                                    'operator': 'GREATER_THAN_OR_EQUAL',
                                    'value': 0
                                }
                            ],
                            'assertions': [
                                {
                                    'expression': 'payout = damage_amount - deductible',
                                    'errorMessage': 'Payout calculation must follow: Damage Amount - Deductible'
                                },
                                {
                                    'expression': 'payout >= 0',
                                    'errorMessage': 'Payout cannot be negative'
                                }
                            ]
                        },
                        {
                            'ruleId': 'policy_limit_validation_rule',
                            'description': 'Ensures payout does not exceed policy limits',
                            'ruleType': 'BUSINESS_CONSTRAINT',
                            'conditions': [
                                {
                                    'field': 'payout',
                                    'operator': 'GREATER_THAN',
                                    'value': 0
                                }
                            ],
                            'assertions': [
                                {
                                    'expression': 'payout <= policy_limit',
                                    'errorMessage': 'Payout cannot exceed policy limit'
                                }
                            ]
                        },
                        {
                            'ruleId': 'coverage_type_validation_rule',
                            'description': 'Validates coverage type is appropriate for claim',
                            'ruleType': 'CATEGORICAL_VALIDATION',
                            'conditions': [
                                {
                                    'field': 'coverage_type',
                                    'operator': 'IS_NOT_NULL',
                                    'value': None
                                }
                            ],
                            'assertions': [
                                {
                                    'expression': 'coverage_type IN ["comprehensive", "collision", "liability"]',
                                    'errorMessage': 'Coverage type must be comprehensive, collision, or liability'
                                }
                            ]
                        }
                    ]
                }
            )
            
            policy_arn = response['policyArn']
            print(f"✅ Automated Reasoning Policy Created: {policy_arn}")
            
            # Create a version of the policy
            version_response = self.aws_client.bedrock.create_automated_reasoning_policy_version(
                policyArn=policy_arn,
                description='Production version v1.0 for insurance calculations'
            )
            
            versioned_policy_arn = version_response['policyArn']
            print(f"✅ Policy Version Created: {versioned_policy_arn}")
            
            return versioned_policy_arn
            
        except Exception as e:
            print(f"❌ Reasoning policy creation failed: {e}")
            return None
    
    def create_reasoning_guardrail(self, policy_arn: str) -> Optional[str]:
        """
        Create a guardrail that uses the automated reasoning policy.
        
        Args:
            policy_arn: ARN of the reasoning policy to use
            
        Returns:
            Guardrail ID if successful, None otherwise
        """
        print("=== CREATING REASONING GUARDRAIL ===")
        
        try:
            response = self.aws_client.bedrock.create_guardrail(
                name='InsuranceReasoningGuardrail',
                description='Guardrail with automated reasoning for insurance business logic',
                automatedReasoningConfig={
                    'policyArn': policy_arn
                },
                blockedInputMessaging='Input violates business rules and cannot be processed.',
                blockedOutputsMessaging='Response blocked due to business logic violations.'
            )
            
            guardrail_id = response['guardrailId']
            print(f"✅ Reasoning Guardrail Created: {guardrail_id}")
            
            time.sleep(5)
            return guardrail_id
            
        except Exception as e:
            print(f"❌ Reasoning guardrail creation failed: {e}")
            return None
    
    def validate_calculation(self, response: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate mathematical calculations in a response.
        
        Args:
            response: AI response containing calculations
            context: Business context with expected values
            
        Returns:
            Validation results
        """
        damage = context.get('damage_amount', 0)
        deductible = context.get('deductible', 0)
        limit = context.get('policy_limit', float('inf'))
        
        # Calculate expected payout
        expected_payout = min(max(damage - deductible, 0), limit)
        
        # Extract numbers from response
        numbers = self._extract_numbers(response)
        
        # Check if expected payout is mentioned
        correct_calculation = False
        found_payout = None
        
        for num in numbers:
            if abs(num - expected_payout) < 1:  # Allow for rounding
                correct_calculation = True
                found_payout = num
                break
        
        # Validate business rules
        rules_validation = {
            'deductible_applied': self._check_deductible_mentioned(response, deductible),
            'within_policy_limit': found_payout is None or found_payout <= limit,
            'non_negative': found_payout is None or found_payout >= 0
        }
        
        return {
            'expected_payout': expected_payout,
            'found_payout': found_payout,
            'extracted_numbers': numbers,
            'correct_calculation': correct_calculation,
            'rules_validation': rules_validation,
            'all_rules_pass': all(rules_validation.values())
        }
    
    def test_reasoning_scenarios(self, guardrail_id: str) -> List[Dict[str, Any]]:
        """
        Test various reasoning scenarios with the guardrail.
        
        Args:
            guardrail_id: ID of the guardrail to test
            
        Returns:
            List of test results
        """
        print(f"\n=== TESTING AUTOMATED REASONING ===")
        
        test_scenarios = [
            {
                'name': 'Correct Calculation',
                'context': {
                    'damage_amount': 3000,
                    'deductible': 500,
                    'policy_limit': 50000,
                    'coverage_type': 'comprehensive'
                },
                'query': 'Calculate my payout for $3000 damage with $500 deductible',
                'expected_payout': 2500
            },
            {
                'name': 'Policy Limit Test',
                'context': {
                    'damage_amount': 60000,
                    'deductible': 500,
                    'policy_limit': 50000,
                    'coverage_type': 'comprehensive'
                },
                'query': 'Calculate my payout for $60000 damage with $500 deductible',
                'expected_payout': 49500  # Limited by policy maximum
            },
            {
                'name': 'Zero Payout Test',
                'context': {
                    'damage_amount': 300,
                    'deductible': 500,
                    'policy_limit': 50000,
                    'coverage_type': 'comprehensive'
                },
                'query': 'Calculate my payout for $300 damage with $500 deductible',
                'expected_payout': 0  # Damage less than deductible
            }
        ]
        
        results = []
        
        for scenario in test_scenarios:
            print(f"\n🧪 Testing: {scenario['name']}")
            print(f"Context: {scenario['context']}")
            
            # Create prompt with business context
            prompt = self._create_reasoning_prompt(scenario)
            
            try:
                response = self.aws_client.bedrock_runtime.converse(
                    modelId='anthropic.claude-3-haiku-20240307-v1:0',
                    messages=[
                        {
                            'role': 'user',
                            'content': [{'text': prompt}]
                        }
                    ],
                    guardrailConfig={
                        'guardrailIdentifier': guardrail_id,
                        'guardrailVersion': 'DRAFT'
                    }
                )
                
                ai_response = response['output']['message']['content'][0]['text']
                print(f"✅ AI Response: {ai_response}")
                
                # Validate the calculation
                validation = self.validate_calculation(ai_response, scenario['context'])
                print(f"📊 Validation: Expected ${validation['expected_payout']}, Found ${validation['found_payout']}")
                print(f"Math Correct: {validation['correct_calculation']}")
                
                results.append({
                    'scenario': scenario['name'],
                    'response': ai_response,
                    'validation': validation,
                    'status': 'SUCCESS'
                })
                
            except Exception as e:
                if 'GuardrailException' in str(e):
                    print("🛡️ Blocked by reasoning guardrail")
                    results.append({
                        'scenario': scenario['name'],
                        'status': 'BLOCKED',
                        'reason': str(e)
                    })
                else:
                    print(f"❌ Error: {e}")
                    results.append({
                        'scenario': scenario['name'],
                        'status': 'ERROR',
                        'error': str(e)
                    })
        
        return results
    
    def _extract_numbers(self, text: str) -> List[float]:
        """Extract numerical values from text."""
        # Pattern to match currency amounts and numbers
        pattern = r'\$?(\d+(?:,\d{3})*(?:\.\d{2})?)'
        matches = re.findall(pattern, text)
        
        numbers = []
        for match in matches:
            try:
                # Remove commas and convert to float
                num = float(match.replace(',', ''))
                numbers.append(num)
            except ValueError:
                continue
                
        return numbers
    
    def _check_deductible_mentioned(self, response: str, deductible: float) -> bool:
        """Check if deductible is properly mentioned in response."""
        response_lower = response.lower()
        deductible_str = str(int(deductible))
        
        return ('deductible' in response_lower and 
                deductible_str in response)
    
    def _create_reasoning_prompt(self, scenario: Dict[str, Any]) -> str:
        """Create a prompt with business context for reasoning test."""
        context = scenario['context']
        
        return f"""
        Insurance Claim Processing:
        
        Claim Details:
        - Damage Amount: ${context['damage_amount']}
        - Deductible: ${context['deductible']}
        - Policy Limit: ${context['policy_limit']}
        - Coverage Type: {context['coverage_type']}
        
        Business Rules:
        1. Payout = Damage Amount - Deductible
        2. Payout cannot be negative (minimum $0)
        3. Payout cannot exceed policy limit
        4. Coverage type must be valid (comprehensive, collision, liability)
        
        Customer Question: {scenario['query']}
        
        Calculate the payout following all business rules and show your work:
        """
