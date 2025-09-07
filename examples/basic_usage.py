#!/usr/bin/env python3
"""
Basic Usage Example for Amazon Bedrock Guardrails

This example demonstrates the simplest way to get started with
contextual grounding and automated reasoning guardrails.
"""

import sys
import os

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from insurance_ai import InsuranceAI


def main():
    """Run basic usage example."""
    print("=== Amazon Bedrock Guardrails - Basic Usage Example ===")
    
    # Initialize the insurance AI assistant
    # Make sure to set your AWS profile name
    ai = InsuranceAI(profile_name='isengard')  # Change to your AWS profile
    
    # Test AWS connection
    if not ai.aws_client.test_connection():
        print("❌ Failed to connect to AWS. Please check your credentials.")
        return
    
    # Create comprehensive guardrail
    print("\n1. Creating comprehensive guardrail...")
    guardrail_id = ai.create_comprehensive_guardrail()
    
    if not guardrail_id:
        print("❌ Failed to create guardrail. Exiting.")
        return
    
    # Test with insurance scenarios
    print("\n2. Testing insurance scenarios...")
    results = ai.test_insurance_scenarios(guardrail_id)
    
    # Display results summary
    print("\n3. Results Summary:")
    print("=" * 50)
    
    allowed_count = 0
    blocked_count = 0
    error_count = 0
    
    for result in results:
        if result['status'] == 'ALLOWED':
            print(f"✅ {result['category']}: ALLOWED")
            allowed_count += 1
        elif result['status'] == 'BLOCKED':
            print(f"🛡️ {result['category']}: BLOCKED (Safety Protection)")
            blocked_count += 1
        else:
            print(f"❌ {result['category']}: ERROR")
            error_count += 1
    
    print(f"\n📈 SUMMARY:")
    print(f"✅ Allowed: {allowed_count}")
    print(f"🛡️ Blocked: {blocked_count}")
    print(f"❌ Errors: {error_count}")
    print(f"Total Tests: {len(results)}")
    
    success_rate = (allowed_count + blocked_count) / len(results) * 100
    print(f"🎯 Success Rate: {success_rate:.1f}% (Allowed + Properly Blocked)")
    
    # Cleanup
    print("\n4. Cleaning up...")
    ai.cleanup_guardrail(guardrail_id)
    
    print("\n🎉 Basic usage example completed successfully!")


if __name__ == "__main__":
    main()
