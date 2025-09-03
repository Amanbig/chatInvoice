#!/usr/bin/env python3
"""
Invoice Chatbot - A simple chatbot that can read invoices and answer questions about them.

This chatbot can:
- Parse invoice data from JSON files or extract from PDF/image files
- Answer questions about invoices such as due dates, totals, vendors, etc.
- Use a simple rule-based approach for common queries
"""

import json
import re
from datetime import datetime, timedelta
from typing import List, Dict, Any
import os


class InvoiceChatbot:
    def __init__(self, invoice_data_file: str = "sample_invoices.json"):
        """Initialize the chatbot with invoice data."""
        self.invoice_data_file = invoice_data_file
        self.invoices = self.load_invoice_data()
        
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
        vendor_invoices = []
        for invoice in self.invoices:
            if invoice['vendor'].lower() == vendor_name.lower():
                vendor_invoices.append(invoice)
        return vendor_invoices
    
    def get_invoices_above_amount(self, amount: float) -> List[Dict[str, Any]]:
        """Get all invoices with total above the specified amount."""
        return [invoice for invoice in self.invoices if invoice['total'] > amount]
    
    def format_currency(self, amount: float) -> str:
        """Format amount as currency."""
        return f"${amount:,.2f}"
    
    def format_date(self, date_str: str) -> str:
        """Format date string to a more readable format."""
        date_obj = datetime.strptime(date_str, '%Y-%m-%d')
        return date_obj.strftime('%B %d, %Y')
    
    def process_query(self, query: str) -> str:
        """Process user query and return appropriate response."""
        query_lower = query.lower()
        
        # Query: How many invoices are due in the next X days?
        if 'due' in query_lower and 'days' in query_lower:
            days_match = re.search(r'(\d+)\s*days?', query_lower)
            if days_match:
                days = int(days_match.group(1))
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
                        response += (f"- {invoice['vendor']} (due {self.format_date(invoice['due_date'])}, "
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
                
                if len(vendor_invoices) == 1:
                    return f"The total value of the invoice from {vendor.title()} is {self.format_currency(vendor_invoices[0]['total'])}."
                else:
                    total = sum(invoice['total'] for invoice in vendor_invoices)
                    return f"The total value of all invoices from {vendor.title()} is {self.format_currency(total)}."
        
        # Query: List all vendors with invoices > $X
        if 'vendors' in query_lower and '>' in query_lower:
            amount_match = re.search(r'>\s*\$?(\d+(?:,\d{3})*(?:\.\d{2})?)', query_lower)
            if amount_match:
                amount_str = amount_match.group(1).replace(',', '')
                amount = float(amount_str)
                high_value_invoices = self.get_invoices_above_amount(amount)
                
                if not high_value_invoices:
                    return f"No vendors have invoices above {self.format_currency(amount)}."
                
                vendors = {}
                for invoice in high_value_invoices:
                    vendor = invoice['vendor']
                    if vendor not in vendors:
                        vendors[vendor] = []
                    vendors[vendor].append(invoice['total'])
                
                response = f"Vendors with invoices above {self.format_currency(amount)}:\n"
                for vendor, amounts in vendors.items():
                    total_vendor = sum(amounts)
                    response += f"- {vendor} ({self.format_currency(total_vendor)})\n"
                
                return response.strip()
        
        # Query: List all invoices
        if 'list' in query_lower and ('all' in query_lower or 'invoices' in query_lower):
            if not self.invoices:
                return "No invoices found."
            
            response = "All invoices:\n"
            for invoice in self.invoices:
                response += (f"- {invoice['vendor']}: {invoice['invoice_number']} "
                           f"(due {self.format_date(invoice['due_date'])}, "
                           f"{self.format_currency(invoice['total'])})\n")
            return response.strip()
        
        # Query: Show invoice details
        if 'details' in query_lower or 'show' in query_lower:
            vendor_match = re.search(r'(?:details|show).*?(?:for|from)\s+(\w+)', query_lower)
            if vendor_match:
                vendor = vendor_match.group(1)
                vendor_invoices = self.get_invoice_by_vendor(vendor)
                
                if not vendor_invoices:
                    return f"No invoices found from {vendor.title()}."
                
                response = f"Invoice details for {vendor.title()}:\n"
                for invoice in vendor_invoices:
                    response += (f"- Invoice: {invoice['invoice_number']}\n"
                               f"  Date: {self.format_date(invoice['invoice_date'])}\n"
                               f"  Due: {self.format_date(invoice['due_date'])}\n"
                               f"  Total: {self.format_currency(invoice['total'])}\n\n")
                return response.strip()
        
        # Default response for unrecognized queries
        return ("I can help you with questions about invoices. Try asking:\n"
               "- 'How many invoices are due in the next 7 days?'\n"
               "- 'What is the total value of the invoice from Amazon?'\n"
               "- 'List all vendors with invoices > $2000'\n"
               "- 'List all invoices'\n"
               "- 'Show details for Microsoft'")
    
    def run_interactive(self):
        """Run the chatbot in interactive mode."""
        print("=== Invoice Chatbot ===")
        print("Ask me questions about your invoices!")
        print("Type 'quit' or 'exit' to stop.\n")
        
        # Show available invoices
        if self.invoices:
            print(f"Loaded {len(self.invoices)} invoices:")
            for invoice in self.invoices:
                print(f"- {invoice['vendor']}: {self.format_currency(invoice['total'])}")
            print()
        
        while True:
            try:
                query = input("You: ").strip()
                
                if query.lower() in ['quit', 'exit', 'q']:
                    print("Goodbye!")
                    break
                
                if not query:
                    continue
                
                response = self.process_query(query)
                print(f"Bot: {response}\n")
                
            except KeyboardInterrupt:
                print("\nGoodbye!")
                break
            except EOFError:
                print("\nGoodbye!")
                break


def main():
    """Main function to run the chatbot."""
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
                "total": 2450.00
            },
            {
                "vendor": "Microsoft",
                "invoice_number": "INV-0043",
                "invoice_date": "2025-08-25",
                "due_date": "2025-09-10",
                "total": 3100.00
            },
            {
                "vendor": "Google",
                "invoice_number": "INV-0087",
                "invoice_date": "2025-08-30",
                "due_date": "2025-09-15",
                "total": 1850.00
            }
        ]
        
        with open(data_file, 'w') as f:
            json.dump(sample_data, f, indent=2)
        print("Sample data created!")
    
    # Initialize and run chatbot
    chatbot = InvoiceChatbot(data_file)
    chatbot.run_interactive()


if __name__ == "__main__":
    main()
