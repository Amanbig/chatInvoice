#!/usr/bin/env python3
"""
LLM-Powered Invoice Chatbot - Uses OpenAI GPT for natural language responses.

This chatbot can:
- Parse invoice data from JSON files or extract from PDF/image files
- Answer questions about invoices using LLM for natural responses
- Handle complex queries with context awareness
- Provide conversational responses about invoice data
"""

import json
import re
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("OpenAI not available. Install with: pip install openai")

# Load environment variables
load_dotenv()


class LLMInvoiceChatbot:
    def __init__(self, invoice_data_file: str = "sample_invoices.json", use_llm: bool = True):
        """Initialize the LLM-powered chatbot with invoice data."""
        self.invoice_data_file = invoice_data_file
        self.invoices = self.load_invoice_data()
        self.use_llm = use_llm and OPENAI_AVAILABLE
        
        # Initialize OpenAI client if available and API key is set
        if self.use_llm:
            api_key = os.getenv('OPENAI_API_KEY')
            if api_key:
                self.client = OpenAI(api_key=api_key)
                print("✅ LLM integration enabled (OpenAI GPT)")
            else:
                self.use_llm = False
                print("⚠️  OpenAI API key not found. Set OPENAI_API_KEY environment variable.")
                print("💡 Falling back to rule-based responses.")
        
        if not self.use_llm:
            print("📝 Using rule-based responses (no LLM)")
            
    def load_invoice_data(self) -> List[Dict[str, Any]]:
        """Load invoice data from JSON file."""
        try:
            with open(self.invoice_data_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Invoice data file {self.invoice_data_file} not found.")
            return []
        except json.JSONDecodeError:
            print(f"Error parsing JSON from {self.invoice_data_file}")
            return []
    
    def get_invoice_context(self) -> str:
        """Generate context string about all invoices for LLM."""
        if not self.invoices:
            return "No invoices available."
        
        context = f"Current date: {datetime.now().strftime('%Y-%m-%d')}\n\n"
        context += "Available invoices:\n"
        
        for i, invoice in enumerate(self.invoices, 1):
            due_date = datetime.strptime(invoice['due_date'], '%Y-%m-%d')
            days_until_due = (due_date - datetime.now()).days
            
            context += f"{i}. Vendor: {invoice['vendor']}\n"
            context += f"   Invoice Number: {invoice['invoice_number']}\n"
            context += f"   Invoice Date: {invoice['invoice_date']}\n"
            context += f"   Due Date: {invoice['due_date']} ({days_until_due} days from now)\n"
            context += f"   Total: ${invoice['total']:,.2f}\n"
            
            if 'description' in invoice:
                context += f"   Description: {invoice['description']}\n"
            context += "\n"
        
        return context
    
    def create_llm_prompt(self, user_query: str) -> str:
        """Create a prompt for the LLM with invoice context."""
        context = self.get_invoice_context()
        
        prompt = f"""You are an intelligent invoice management assistant. You have access to invoice data and can answer questions about invoices, due dates, vendors, and amounts.

{context}

Instructions:
- Answer questions about the invoices clearly and concisely
- When mentioning amounts, format them as currency (e.g., $2,450.00)
- When mentioning dates, use readable format (e.g., "September 5, 2025")
- For due date questions, calculate from the current date
- Be conversational but professional
- If asked about invoices not in the data, say so clearly
- Always base your answers on the actual invoice data provided

User Question: {user_query}

Answer:"""
        
        return prompt
    
    def get_llm_response(self, user_query: str) -> str:
        """Get response from LLM."""
        if not self.use_llm:
            return self.get_rule_based_response(user_query)
        
        try:
            prompt = self.create_llm_prompt(user_query)
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful invoice management assistant."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.3
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            print(f"LLM Error: {e}")
            print("Falling back to rule-based response...")
            return self.get_rule_based_response(user_query)
    
    def get_rule_based_response(self, user_query: str) -> str:
        """Fallback rule-based response system."""
        query_lower = user_query.lower()
        
        # Query: How many invoices are due in the next X days?
        if 'due' in query_lower and 'days' in query_lower:
            days_match = re.search(r'(\d+)\s*days?', query_lower)
            days = int(days_match.group(1)) if days_match else 7
            
            due_invoices = self.get_invoices_due_in_days(days)
            
            if not due_invoices:
                return f"No invoices are due in the next {days} days."
            
            if len(due_invoices) == 1:
                invoice = due_invoices[0]
                return (f"1 invoice is due in the next {days} days: "
                       f"{invoice['vendor']} (due {self.format_date(invoice['due_date'])}, "
                       f"{self.format_currency(invoice['total'])})")
            else:
                response = f"{len(due_invoices)} invoices are due in the next {days} days:\n"
                for invoice in due_invoices:
                    response += (f"• {invoice['vendor']} (due {self.format_date(invoice['due_date'])}, "
                               f"{self.format_currency(invoice['total'])})\n")
                return response.strip()
        
        # Query: What is the total value of invoice from [vendor]?
        if 'total' in query_lower and 'from' in query_lower:
            vendor_match = re.search(r'from\s+(\w+)', query_lower)
            if vendor_match:
                vendor = vendor_match.group(1)
                vendor_invoices = self.get_invoice_by_vendor(vendor)
                
                if not vendor_invoices:
                    return f"No invoices found from {vendor.title()}."
                
                total = sum(invoice['total'] for invoice in vendor_invoices)
                return f"The total value of invoices from {vendor.title()} is {self.format_currency(total)}."
        
        # Query: List vendors with invoices > $X
        if 'vendors' in query_lower and '>' in query_lower:
            amount_match = re.search(r'>\s*\$?(\d+(?:,\d{3})*(?:\.\d{2})?)', query_lower)
            if amount_match:
                amount_str = amount_match.group(1).replace(',', '')
                amount = float(amount_str)
                
                vendors = {}
                for invoice in self.invoices:
                    if invoice['total'] > amount:
                        vendor = invoice['vendor']
                        if vendor not in vendors:
                            vendors[vendor] = 0
                        vendors[vendor] += invoice['total']
                
                if not vendors:
                    return f"No vendors have invoices above {self.format_currency(amount)}."
                
                response = f"Vendors with invoices above {self.format_currency(amount)}:\n"
                for vendor, total in vendors.items():
                    response += f"• {vendor} ({self.format_currency(total)})\n"
                
                return response.strip()
        
        # Default help response
        return ("I can help you with invoice questions! Try asking:\n"
               "• 'How many invoices are due in the next 7 days?'\n"
               "• 'What is the total value of the invoice from Amazon?'\n"
               "• 'List all vendors with invoices > $2000'\n"
               "• 'Show me all invoices'\n"
               "• 'Tell me about Microsoft invoices'")
    
    def get_invoices_due_in_days(self, days: int) -> List[Dict[str, Any]]:
        """Get invoices due within the specified number of days."""
        today = datetime.now().date()
        target_date = today + timedelta(days=days)
        
        due_invoices = []
        for invoice in self.invoices:
            due_date = datetime.strptime(invoice['due_date'], '%Y-%m-%d').date()
            if today <= due_date <= target_date:
                due_invoices.append(invoice)
        
        return due_invoices
    
    def get_invoice_by_vendor(self, vendor_name: str) -> List[Dict[str, Any]]:
        """Get all invoices from a specific vendor."""
        return [inv for inv in self.invoices if inv['vendor'].lower() == vendor_name.lower()]
    
    def format_currency(self, amount: float) -> str:
        """Format amount as currency."""
        return f"${amount:,.2f}"
    
    def format_date(self, date_str: str) -> str:
        """Format date string to a more readable format."""
        date_obj = datetime.strptime(date_str, '%Y-%m-%d')
        return date_obj.strftime('%B %d, %Y')
    
    def process_query(self, query: str) -> str:
        """Process user query and return appropriate response."""
        if self.use_llm:
            return self.get_llm_response(query)
        else:
            return self.get_rule_based_response(query)
    
    def run_interactive(self):
        """Run the chatbot in interactive mode."""
        print("=== LLM-Powered Invoice Chatbot ===")
        print("Ask me questions about your invoices!")
        print("Type 'quit' or 'exit' to stop.\n")
        
        # Show available invoices
        if self.invoices:
            print(f"Loaded {len(self.invoices)} invoices:")
            for invoice in self.invoices:
                print(f"• {invoice['vendor']}: {self.format_currency(invoice['total'])}")
            print()
        
        print("💡 Example questions:")
        print("• How many invoices are due in the next 7 days?")
        print("• What's the total amount from Amazon?")
        print("• Which vendors have invoices over $2000?")
        print("• Tell me about the Microsoft invoice")
        print()
        
        while True:
            try:
                query = input("You: ").strip()
                
                if query.lower() in ['quit', 'exit', 'q']:
                    print("Goodbye! 👋")
                    break
                
                if not query:
                    continue
                
                print("Bot: ", end="")
                response = self.process_query(query)
                print(f"{response}\n")
                
            except KeyboardInterrupt:
                print("\nGoodbye! 👋")
                break
            except EOFError:
                print("\nGoodbye! 👋")
                break


def main():
    """Main function to run the LLM chatbot."""
    # Check if sample data file exists
    data_file = "sample_invoices.json"
    if not os.path.exists(data_file):
        print(f"Creating sample invoice data in {data_file}...")
        sample_data = [
            {
                "vendor": "Amazon",
                "invoice_number": "INV-0012",
                "invoice_date": "2025-08-20",
                "due_date": "2025-09-05",
                "total": 2450.00,
                "description": "AWS Cloud Services - EC2, S3, Data Transfer"
            },
            {
                "vendor": "Microsoft",
                "invoice_number": "INV-0043",
                "invoice_date": "2025-08-25",
                "due_date": "2025-09-10",
                "total": 3100.00,
                "description": "Azure Services and Office 365 Licenses"
            },
            {
                "vendor": "Google",
                "invoice_number": "INV-0087",
                "invoice_date": "2025-08-30",
                "due_date": "2025-09-15",
                "total": 1850.00,
                "description": "Google Cloud Platform Services"
            }
        ]
        
        with open(data_file, 'w') as f:
            json.dump(sample_data, f, indent=2)
        print("Sample data created!")
    
    # Initialize and run chatbot
    chatbot = LLMInvoiceChatbot(data_file)
    chatbot.run_interactive()


if __name__ == "__main__":
    main()
