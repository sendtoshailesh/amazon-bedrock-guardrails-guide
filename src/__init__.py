"""
Amazon Bedrock Guardrails Implementation Guide

A comprehensive library for implementing contextual grounding and automated reasoning
with Amazon Bedrock Guardrails.
"""

__version__ = "1.0.0"
__author__ = "Amazon Bedrock Guardrails Team"
__email__ = "bedrock-guardrails@example.com"

from .insurance_ai import InsuranceAI
from .contextual_grounding import ContextualGrounding
from .automated_reasoning import AutomatedReasoning

__all__ = [
    "InsuranceAI",
    "ContextualGrounding", 
    "AutomatedReasoning"
]
