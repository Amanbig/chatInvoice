#!/usr/bin/env python3
"""
Test script for the LLM-powered Invoice Chatbot.
"""

from llm_chatbot_invoice import LLMInvoiceChatbot
import json

def test_llm_chatbot():
    """Test the LLM-powered invoice chatbot."""
    print("🤖 LLM Invoice Chatbot Test")
    print("=" * 40)
    
    # Initialize chatbot
    chatbot = LLMInvoiceChatbot()
    
    # Display summary
    print("\n📊 Current Invoice Data:")
    print("-" * 25)
    with open("sample_invoices.json", 'r') as f:
        invoices = json.load(f)
    
    for inv in invoices:
        print(f"• {inv['vendor']}: {inv['invoice_number']} - ${inv['total']:,.2f} (due {inv['due_date']})")
    
    # Test queries - mix of exact matches and more natural language
    test_queries = [
        "How many invoices are due in the next 7 days?",
        "What's the total amount from Amazon?", 
        "Which vendors have invoices over $2000?",
        "Tell me about the Microsoft invoice",
        "What invoices should I prioritize paying first?",
        "Which invoice has the highest amount?",
        "Are there any invoices from Google?",
        "What's our total outstanding amount across all vendors?"
    ]
    
    print(f"\n🔍 Testing Chatbot with {'LLM' if chatbot.use_llm else 'Rule-Based'} Responses:")
    print("=" * 50)
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{i}. Question: {query}")
        try:
            response = chatbot.process_query(query)
            response_type = "🤖 LLM" if chatbot.use_llm else "📝 Rule-Based"
            print(f"   {response_type}: {response}")
        except Exception as e:
            print(f"   ❌ Error: {e}")
        print("-" * 35)
    
    print("\n✅ All tests completed!")
    
    if not chatbot.use_llm:
        print("\n💡 To enable LLM responses:")
        print("   1. Get an OpenAI API key from https://platform.openai.com/api-keys")
        print("   2. Create a .env file with: OPENAI_API_KEY=your_key_here")
        print("   3. Run the script again")
    
    print("\n🚀 To run interactive mode: python llm_chatbot_invoice.py")

if __name__ == "__main__":
    test_llm_chatbot()
