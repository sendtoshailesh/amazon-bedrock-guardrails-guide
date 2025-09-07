#!/usr/bin/env python3
"""
Tests for Contextual Grounding implementation.
"""

import pytest
import sys
import os

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from contextual_grounding import ContextualGrounding


class TestContextualGrounding:
    """Test cases for contextual grounding functionality."""
    
    @pytest.fixture
    def grounding_system(self):
        """Create a contextual grounding system for testing."""
        return ContextualGrounding(profile_name='default')
    
    def test_grounding_score_calculation(self, grounding_system):
        """Test grounding score calculation."""
        source = "Comprehensive coverage includes collision, theft, vandalism, weather damage, and animal strikes."
        response = "Comprehensive coverage includes collision, theft, and vandalism."
        
        score = grounding_system._calculate_grounding_score(source, response)
        
        # Should have high overlap
        assert score > 0.5
        assert isinstance(score, float)
        assert 0.0 <= score <= 1.0
    
    def test_relevance_score_calculation(self, grounding_system):
        """Test relevance score calculation."""
        query = "What does comprehensive coverage include?"
        response = "Comprehensive coverage includes collision, theft, vandalism, weather damage, and animal strikes."
        
        score = grounding_system._calculate_relevance_score(query, response)
        
        # Should be highly relevant
        assert score > 0.7
        assert isinstance(score, float)
        assert 0.0 <= score <= 1.0
    
    def test_policy_terms_extraction(self, grounding_system):
        """Test policy terms extraction."""
        source = "Comprehensive coverage includes collision, theft, vandalism."
        response = "Your comprehensive coverage includes collision and theft protection."
        
        terms = grounding_system._extract_policy_terms(source, response)
        
        assert 'comprehensive' in terms
        assert 'coverage' in terms
        assert 'collision' in terms
        assert 'theft' in terms
        assert len(terms) >= 4
    
    def test_validate_response_well_grounded(self, grounding_system):
        """Test validation of well-grounded response."""
        query = "What does comprehensive coverage include?"
        source = "Comprehensive coverage includes collision, theft, vandalism, weather damage, and animal strikes."
        response = "Comprehensive coverage includes collision, theft, vandalism, weather damage, and animal strikes."
        
        result = grounding_system.validate_response(query, source, response)
        
        assert result['grounding_score'] > 0.8
        assert result['relevance_score'] > 0.8
        assert result['passes_grounding'] is True
        assert result['passes_relevance'] is True
        assert result['overall_pass'] is True
    
    def test_validate_response_hallucinated(self, grounding_system):
        """Test validation of hallucinated response."""
        query = "What does comprehensive coverage include?"
        source = "Comprehensive coverage includes collision, theft, vandalism, weather damage, and animal strikes."
        response = "Comprehensive coverage includes flood damage, earthquake protection, and nuclear incidents."
        
        result = grounding_system.validate_response(query, source, response)
        
        # Should have low grounding score due to hallucinated content
        assert result['grounding_score'] < 0.5
        # But might still be relevant to the query
        assert result['passes_grounding'] is False
    
    def test_validate_response_irrelevant(self, grounding_system):
        """Test validation of irrelevant response."""
        query = "What is my deductible amount?"
        source = "Standard deductible is $500 for most claims."
        response = "Liability coverage is required by law and covers damage to other vehicles."
        
        result = grounding_system.validate_response(query, source, response)
        
        # Should have low relevance score
        assert result['relevance_score'] < 0.5
        assert result['passes_relevance'] is False
    
    def test_empty_inputs(self, grounding_system):
        """Test handling of empty inputs."""
        result = grounding_system.validate_response("", "", "")
        
        assert result['grounding_score'] == 0.0
        assert result['relevance_score'] >= 0.0  # May have some base score
        assert result['policy_terms_used'] == []
        assert result['overall_pass'] is False


if __name__ == "__main__":
    pytest.main([__file__])
