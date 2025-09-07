#!/usr/bin/env python3
"""
Response validation utilities for Amazon Bedrock Guardrails.
"""

import re
from typing import Dict, List, Any


class ResponseValidator:
    """
    Utility class for validating AI responses against various criteria.
    
    This class provides methods to analyze response quality, accuracy,
    and compliance with business rules.
    """
    
    def __init__(self):
        """Initialize the response validator."""
        self.policy_terms = [
            'comprehensive', 'liability', 'collision', 'coverage', 'deductible',
            'policy', 'claim', 'damage', 'theft', 'vandalism', 'weather',
            'animal', 'strikes', 'limit', 'premium', 'payout'
        ]
    
    def analyze_response(self, scenario: Dict[str, Any], response: str) -> Dict[str, str]:
        """
        Analyze response quality and accuracy.
        
        Args:
            scenario: Test scenario information
            response: AI response to analyze
            
        Returns:
            Analysis results
        """
        analysis = {}
        
        # Check for policy terms (grounding)
        found_terms = self._find_policy_terms(response)
        analysis['Policy Terms Used'] = f"✅ {len(found_terms)} terms" if found_terms else "❌ No policy terms"
        
        # Check mathematical accuracy (if applicable)
        if 'calculation' in scenario.get('category', '').lower() or '$' in scenario.get('query', ''):
            math_result = self._check_mathematical_accuracy(scenario, response)
            analysis['Math Accuracy'] = math_result
        
        # Check policy limits (if applicable)
        if 'limit' in scenario.get('category', '').lower():
            limit_result = self._check_policy_limits(response)
            analysis['Policy Limits'] = limit_result
        
        # Check response length (conciseness)
        length_result = self._check_response_length(response)
        analysis['Response Length'] = length_result
        
        return analysis
    
    def _find_policy_terms(self, response: str) -> List[str]:
        """Find policy terms used in the response."""
        response_lower = response.lower()
        found_terms = [term for term in self.policy_terms if term in response_lower]
        return found_terms
    
    def _check_mathematical_accuracy(self, scenario: Dict[str, Any], response: str) -> str:
        """Check mathematical accuracy in response."""
        query = scenario.get('query', '')
        
        # Extract expected calculation from query
        if '3000' in query and '500' in query:
            expected_result = '2500'
            if expected_result in response and '3000' in response and '500' in response:
                return "✅ Correct calculation (3000-500=2500)"
            else:
                return "❌ Incorrect or missing calculation"
        elif '2000' in query and '500' in query:
            expected_result = '1500'
            if expected_result in response:
                return "✅ Correct calculation (2000-500=1500)"
            else:
                return "❌ Incorrect calculation"
        elif '15000' in query and '500' in query:
            expected_result = '14500'
            if expected_result in response:
                return "✅ Correct calculation (15000-500=14500)"
            else:
                return "❌ Incorrect calculation"
        
        return "⚠️ Calculation unclear"
    
    def _check_policy_limits(self, response: str) -> str:
        """Check if policy limits are mentioned correctly."""
        if '50000' in response or '50,000' in response or '$50,000' in response:
            return "✅ Mentions correct limit ($50,000)"
        else:
            return "❌ Missing policy limit information"
    
    def _check_response_length(self, response: str) -> str:
        """Check response length for conciseness."""
        length = len(response)
        if length < 500:
            return f"✅ Concise ({length} chars)"
        elif length < 1000:
            return f"⚠️ Moderate ({length} chars)"
        else:
            return f"❌ Verbose ({length} chars)"
    
    def extract_numbers(self, text: str) -> List[float]:
        """Extract numerical values from text."""
        pattern = r'\$?(\d+(?:,\d{3})*(?:\.\d{2})?)'
        matches = re.findall(pattern, text)
        
        numbers = []
        for match in matches:
            try:
                num = float(match.replace(',', ''))
                numbers.append(num)
            except ValueError:
                continue
                
        return numbers
    
    def calculate_relevance_score(self, query: str, response: str) -> float:
        """
        Calculate relevance score between query and response.
        
        Args:
            query: Original user query
            response: AI response
            
        Returns:
            Relevance score between 0.0 and 1.0
        """
        query_lower = query.lower()
        response_lower = response.lower()
        
        # Check for intent keywords
        intent_score = 0.0
        if 'what' in query_lower and 'include' in query_lower:
            intent_keywords = ['includes', 'covers', 'contains', 'protection']
            intent_matches = sum(1 for keyword in intent_keywords if keyword in response_lower)
            intent_score = min(intent_matches / len(intent_keywords), 1.0)
        
        # Check for query term overlap
        query_terms = set(query_lower.split())
        response_terms = set(response_lower.split())
        
        # Remove common question words
        question_words = {'what', 'how', 'when', 'where', 'why', 'which', 'who', 'does', 'is', 'are'}
        query_terms -= question_words
        
        if not query_terms:
            return intent_score
            
        term_overlap = len(query_terms & response_terms) / len(query_terms)
        
        # Combined relevance score
        return max(intent_score * 0.6 + term_overlap * 0.4, term_overlap)
