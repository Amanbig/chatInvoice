#!/usr/bin/env python3
"""
Test script for the Invoice Chatbot - demonstrates key functionality.
"""

from chatbot_invoice import InvoiceChatbot
import json

def test_chatbot():
    """Test the invoice chatbot with sample queries."""
    print("🤖 Invoice Chatbot Test")
    print("=" * 40)
    
    # Initialize chatbot
    chatbot = InvoiceChatbot()
    
    # Display summary
    print("\n📊 Current Invoice Data:")
    print("-" * 25)
    with open("sample_invoices.json", 'r') as f:
        invoices = json.load(f)
    
    for inv in invoices:
        print(f"• {inv['vendor']}: {inv['invoice_number']} - ${inv['total']:,.2f} (due {inv['due_date']})")
    
    # Test queries
    test_queries = [
        "How many invoices are due in the next 7 days?",
        "What is the total value of the invoice from Amazon?", 
        "List all vendors with invoices > $2000",
        "Show details for Microsoft",
        "List all invoices",
        "How many invoices are due in the next 15 days?"
    ]
    
    print("\n🔍 Testing Chatbot Queries:")
    print("=" * 40)
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{i}. Question: {query}")
        response = chatbot.process_query(query)
        print(f"   Answer: {response}")
        print("-" * 35)
    
    print("\n✅ All tests completed successfully!")
    print("\n💡 To run the interactive chatbot, use: python chatbot_invoice.py")

if __name__ == "__main__":
    test_chatbot()
