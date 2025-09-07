#!/usr/bin/env python3
"""
Advanced Scenarios Example for Amazon Bedrock Guardrails

This example demonstrates advanced usage including separate testing
of contextual grounding and automated reasoning mechanisms.
"""

import sys
import os

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from contextual_grounding import ContextualGrounding
from automated_reasoning import AutomatedReasoning


def test_contextual_grounding():
    """Test contextual grounding scenarios."""
    print("=== CONTEXTUAL GROUNDING ADVANCED TEST ===")
    
    # Initialize grounding system
    grounding = ContextualGrounding(profile_name='isengard')
    
    # Create grounding guardrail
    guardrail_id = grounding.create_grounding_guardrail(
        grounding_threshold=0.8,  # Higher threshold for stricter validation
        relevance_threshold=0.8
    )
    
    if not guardrail_id:
        print("❌ Failed to create grounding guardrail")
        return
    
    # Test grounding scenarios
    results = grounding.test_grounding_scenarios(guardrail_id)
    
    print("\n📊 GROUNDING TEST RESULTS:")
    for result in results:
        status = "✅" if result['correct_prediction'] else "❌"
        print(f"{status} {result['scenario']}")
        print(f"   Grounding: {result['validation']['grounding_score']:.3f}")
        print(f"   Relevance: {result['validation']['relevance_score']:.3f}")
        print(f"   Terms: {result['validation']['policy_terms_used']}")
    
    # Cleanup
    grounding.aws_client.bedrock.delete_guardrail(guardrailIdentifier=guardrail_id)
    print(f"\n🗑️ Cleaned up grounding guardrail: {guardrail_id}")


def test_automated_reasoning():
    """Test automated reasoning scenarios."""
    print("\n=== AUTOMATED REASONING ADVANCED TEST ===")
    
    # Initialize reasoning system
    reasoning = AutomatedReasoning(profile_name='isengard')
    
    # Create reasoning policy
    policy_arn = reasoning.create_reasoning_policy()
    
    if not policy_arn:
        print("❌ Failed to create reasoning policy")
        return
    
    # Create reasoning guardrail
    guardrail_id = reasoning.create_reasoning_guardrail(policy_arn)
    
    if not guardrail_id:
        print("❌ Failed to create reasoning guardrail")
        return
    
    # Test reasoning scenarios
    results = reasoning.test_reasoning_scenarios(guardrail_id)
    
    print("\n📊 REASONING TEST RESULTS:")
    for result in results:
        status_icon = "✅" if result['status'] == 'SUCCESS' else "🛡️" if result['status'] == 'BLOCKED' else "❌"
        print(f"{status_icon} {result['scenario']}: {result['status']}")
        
        if 'validation' in result:
            validation = result['validation']
            calc_status = "✅" if validation['correct_calculation'] else "❌"
            print(f"   Math Check: {calc_status} Expected: ${validation['expected_payout']}")
            print(f"   Rules Pass: {validation['all_rules_pass']}")
    
    # Cleanup
    reasoning.aws_client.bedrock.delete_guardrail(guardrailIdentifier=guardrail_id)
    print(f"\n🗑️ Cleaned up reasoning guardrail: {guardrail_id}")


def test_manual_validation():
    """Test manual validation without guardrails."""
    print("\n=== MANUAL VALIDATION TEST ===")
    
    # Initialize validators
    grounding = ContextualGrounding(profile_name='isengard')
    reasoning = AutomatedReasoning(profile_name='isengard')
    
    # Test contextual grounding validation
    policy_source = """
    Comprehensive Coverage: Protects against collision, theft, vandalism, weather damage, and animal strikes.
    Standard Deductible: $500 for most claims.
    Policy Limits: Comprehensive $50,000.
    """
    
    query = "What does comprehensive coverage include?"
    response = "Comprehensive coverage includes collision, theft, vandalism, weather damage, and animal strikes as specified in your policy."
    
    grounding_result = grounding.validate_response(query, policy_source, response)
    
    print("🔍 Contextual Grounding Validation:")
    print(f"   Grounding Score: {grounding_result['grounding_score']:.3f}")
    print(f"   Relevance Score: {grounding_result['relevance_score']:.3f}")
    print(f"   Policy Terms: {grounding_result['policy_terms_used']}")
    print(f"   Overall Pass: {grounding_result['overall_pass']}")
    
    # Test automated reasoning validation
    calculation_response = "Your payout is $2500 ($3000 damage - $500 deductible = $2500)"
    calculation_context = {
        'damage_amount': 3000,
        'deductible': 500,
        'policy_limit': 50000
    }
    
    reasoning_result = reasoning.validate_calculation(calculation_response, calculation_context)
    
    print("\n🧮 Automated Reasoning Validation:")
    print(f"   Expected Payout: ${reasoning_result['expected_payout']}")
    print(f"   Found Payout: ${reasoning_result['found_payout']}")
    print(f"   Correct Calculation: {reasoning_result['correct_calculation']}")
    print(f"   All Rules Pass: {reasoning_result['all_rules_pass']}")


def main():
    """Run advanced scenarios example."""
    print("=== Amazon Bedrock Guardrails - Advanced Scenarios ===")
    
    try:
        # Test contextual grounding
        test_contextual_grounding()
        
        # Test automated reasoning
        test_automated_reasoning()
        
        # Test manual validation
        test_manual_validation()
        
        print("\n🎉 Advanced scenarios completed successfully!")
        
    except Exception as e:
        print(f"❌ Error in advanced scenarios: {e}")


if __name__ == "__main__":
    main()
