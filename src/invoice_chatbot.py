"""
Main Invoice Chatbot Module - Combines parsing and chat functionality.
"""

import json
import re
import os
import argparse
from datetime import datetime, timedelta
from typing import List, Dict, Any

from invoice_parser import InvoiceParser
from llm_provider import LLMProvider


class InvoiceChatbot:
    """Complete invoice chatbot with parsing and chat capabilities."""
    
    def __init__(self, invoice_data_file: str = "invoices.json", provider: str = "auto"):
        """Initialize the chatbot with invoice data and parsing capabilities."""
        self.invoice_data_file = invoice_data_file
        self.invoices = self.load_invoice_data()
        self.parser = InvoiceParser()
        self.llm_provider = LLMProvider(provider)
    
    def load_invoice_data(self) -> List[Dict[str, Any]]:
        """Load invoice data from JSON file."""
        try:
            with open(self.invoice_data_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Invoice data file {self.invoice_data_file} not found. Starting with empty list.")
            return []
        except json.JSONDecodeError:
            print(f"Error parsing JSON from {self.invoice_data_file}")
            return []
    
    def save_invoice_data(self):
        """Save current invoice data to JSON file."""
        try:
            with open(self.invoice_data_file, 'w') as f:
                json.dump(self.invoices, f, indent=2)
            print(f"✅ Saved {len(self.invoices)} invoices to {self.invoice_data_file}")
        except Exception as e:
            print(f"Error saving invoice data: {e}")
    
    def add_invoice_from_file(self, file_path: str) -> bool:
        """Parse and add invoice from PDF or image file."""
        try:
            invoice_data = self.parser.parse_invoice_file(file_path)
            
            if not invoice_data:
                print("❌ Could not extract invoice data from file")
                return False
            
            # Add source file info
            invoice_data['source_file'] = os.path.basename(file_path)
            invoice_data['parsed_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Add to invoices list
            self.invoices.append(invoice_data)
            print(f"✅ Added invoice from {file_path}")
            return True
            
        except Exception as e:
            print(f"❌ Error parsing file {file_path}: {e}")
            return False
    
    def add_invoice_from_directory(self, directory_path: str) -> int:
        """Parse and add all invoices from a directory."""
        if not os.path.exists(directory_path):
            print(f"❌ Directory not found: {directory_path}")
            return 0
        
        supported_extensions = ['.pdf', '.png', '.jpg', '.jpeg', '.tiff', '.bmp']
        added_count = 0
        
        print(f"📁 Scanning directory: {directory_path}")
        
        for filename in os.listdir(directory_path):
            file_path = os.path.join(directory_path, filename)
            file_ext = os.path.splitext(filename)[1].lower()
            
            if file_ext in supported_extensions and os.path.isfile(file_path):
                print(f"\n📄 Processing: {filename}")
                if self.add_invoice_from_file(file_path):
                    added_count += 1
        
        print(f"\n✅ Added {added_count} invoices from directory")
        return added_count
    
    def get_invoice_context(self) -> str:
        """Generate context string about all invoices for LLM."""
        if not self.invoices:
            return "No invoices available."
        
        context = f"Current date: {datetime.now().strftime('%Y-%m-%d')}\n\n"
        context += "Available invoices:\n"
        
        for i, invoice in enumerate(self.invoices, 1):
            context += f"{i}. Vendor: {invoice.get('vendor', 'Unknown')}\n"
            context += f"   Invoice Number: {invoice.get('invoice_number', 'N/A')}\n"
            context += f"   Invoice Date: {invoice.get('invoice_date', 'N/A')}\n"
            context += f"   Due Date: {invoice.get('due_date', 'N/A')}\n"
            context += f"   Total: ${invoice.get('total', 0):,.2f}\n"
            
            if 'source_file' in invoice:
                context += f"   Source: {invoice['source_file']}\n"
            context += "\n"
        
        return context
    
    def get_rule_based_response(self, user_query: str) -> str:
        """Fallback rule-based response system."""
        query_lower = user_query.lower()
        
        if not self.invoices:
            return "No invoices available. Try parsing some invoice files first!"
        
        # Query: How many invoices are due in the next X days?
        if 'due' in query_lower and 'days' in query_lower:
            days_match = re.search(r'(\d+)\s*days?', query_lower)
            days = int(days_match.group(1)) if days_match else 7
            
            due_invoices = self.get_invoices_due_in_days(days)
            
            if not due_invoices:
                return f"No invoices are due in the next {days} days."
            
            response = f"{len(due_invoices)} invoice(s) due in the next {days} days:\n"
            for inv in due_invoices:
                response += f"• {inv.get('vendor', 'Unknown')} ({self.format_currency(inv.get('total', 0))})\n"
            return response.strip()
        
        # Query: What is the total value of invoice from [vendor]?
        if 'total' in query_lower and 'from' in query_lower:
            vendor_match = re.search(r'from\s+(\w+)', query_lower)
            if vendor_match:
                vendor = vendor_match.group(1)
                vendor_invoices = self.get_invoice_by_vendor(vendor)
                
                if not vendor_invoices:
                    return f"No invoices found from {vendor.title()}."
                
                total = sum(inv.get('total', 0) for inv in vendor_invoices)
                return f"The total value of invoices from {vendor.title()} is {self.format_currency(total)}."
        
        # Default help response
        return ("I can help you with invoice questions! Try asking:\n"
               "• 'How many invoices are due in the next 7 days?'\n"
               "• 'What is the total value of invoices from Amazon?'\n"
               "• 'List all invoices'\n"
               "• 'Show me invoice details'")
    
    def get_invoices_due_in_days(self, days: int) -> List[Dict[str, Any]]:
        """Get invoices due within the specified number of days."""
        today = datetime.now().date()
        target_date = today + timedelta(days=days)
        
        due_invoices = []
        for invoice in self.invoices:
            due_date_str = invoice.get('due_date')
            if not due_date_str:
                continue
                
            try:
                due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
                if today <= due_date <= target_date:
                    due_invoices.append(invoice)
            except ValueError:
                continue
        
        return due_invoices
    
    def get_invoice_by_vendor(self, vendor_name: str) -> List[Dict[str, Any]]:
        """Get all invoices from a specific vendor."""
        return [inv for inv in self.invoices 
                if inv.get('vendor', '').lower() == vendor_name.lower()]
    
    def format_currency(self, amount: float) -> str:
        """Format amount as currency."""
        return f"${amount:,.2f}"
    
    def format_date(self, date_str: str) -> str:
        """Format date string to a more readable format."""
        try:
            date_obj = datetime.strptime(date_str, '%Y-%m-%d')
            return date_obj.strftime('%B %d, %Y')
        except ValueError:
            return date_str
    
    def process_query(self, query: str) -> str:
        """Process user query and return appropriate response."""
        # Try LLM first if available
        if self.llm_provider.is_available():
            invoice_context = self.get_invoice_context()
            llm_response = self.llm_provider.get_response(query, invoice_context)
            if llm_response:
                return llm_response
        
        # Fall back to rule-based response
        return self.get_rule_based_response(query)
    
    def show_invoices_summary(self):
        """Show summary of all loaded invoices."""
        if not self.invoices:
            print("📋 No invoices loaded.")
            return
        
        print(f"\n📋 Invoice Summary ({len(self.invoices)} invoices):")
        print("=" * 50)
        
        total_amount = 0
        for i, invoice in enumerate(self.invoices, 1):
            vendor = invoice.get('vendor', 'Unknown')
            total = invoice.get('total', 0)
            due_date = invoice.get('due_date', 'N/A')
            source = invoice.get('source_file', 'JSON data')
            
            print(f"{i}. {vendor}: {self.format_currency(total)} (due: {due_date}) [{source}]")
            total_amount += total
        
        print("-" * 50)
        print(f"Total Amount: {self.format_currency(total_amount)}")
    
    def run_interactive(self):
        """Run the chatbot in interactive mode."""
        print("=== Complete Invoice Chatbot ===")
        print("Parse invoices from files and chat with them!")
        print("\nCommands:")
        print("• 'parse <file_path>' - Parse invoice from PDF/image")
        print("• 'parse-dir <directory>' - Parse all invoices from directory")
        print("• 'summary' - Show all invoices")
        print("• 'save' - Save invoices to JSON")
        print("• 'providers' - Show LLM provider status")
        print("• 'switch <provider>' - Switch to different LLM provider")
        print("• 'quit' - Exit")
        print("• Or ask questions about your invoices!")
        
        self.show_invoices_summary()
        
        print("\n💡 Example questions:")
        print("• How many invoices are due in the next 7 days?")
        print("• What's the total amount from Amazon?")
        print("• Which vendors have invoices over $2000?")
        print()
        
        while True:
            try:
                query = input("You: ").strip()
                
                if query.lower() in ['quit', 'exit', 'q']:
                    print("Goodbye! 👋")
                    break
                
                if not query:
                    continue
                
                # Handle special commands
                if query.startswith('parse '):
                    file_path = query[6:].strip()
                    if self.add_invoice_from_file(file_path):
                        self.save_invoice_data()
                    continue
                
                if query.startswith('parse-dir '):
                    dir_path = query[10:].strip()
                    count = self.add_invoice_from_directory(dir_path)
                    if count > 0:
                        self.save_invoice_data()
                    continue
                
                if query.lower() in ['summary', 'sum']:
                    self.show_invoices_summary()
                    continue
                
                if query.lower() == 'save':
                    self.save_invoice_data()
                    continue
                
                if query.lower() == 'providers':
                    LLMProvider.print_provider_status()
                    continue
                
                if query.startswith('switch '):
                    provider_name = query[7:].strip()
                    print(f"🔄 Switching to {provider_name}...")
                    self.llm_provider = LLMProvider(provider_name)
                    continue
                
                # Process as chat query
                response = self.process_query(query)
                print(f"Bot: {response}\n")
                
            except KeyboardInterrupt:
                print("\nGoodbye! 👋")
                break
            except Exception as e:
                print(f"Error: {e}")


def main():
    """Main function to run the complete invoice chatbot."""
    parser = argparse.ArgumentParser(description='Complete Invoice Chatbot - Parse and Chat')
    parser.add_argument('--provider', choices=['auto', 'openai', 'anthropic', 'gemini', 'mistral', 'ollama', 'cohere'], 
                       default='auto', help='LLM provider to use')
    parser.add_argument('--data-file', default='invoices.json',
                       help='Invoice data file')
    parser.add_argument('--parse-file', help='Parse single invoice file')
    parser.add_argument('--parse-dir', help='Parse all invoices from directory')
    
    args = parser.parse_args()
    
    # Initialize chatbot
    chatbot = InvoiceChatbot(args.data_file, args.provider)
    
    # Handle file parsing arguments
    if args.parse_file:
        print(f"Parsing file: {args.parse_file}")
        if chatbot.add_invoice_from_file(args.parse_file):
            chatbot.save_invoice_data()
    
    if args.parse_dir:
        print(f"Parsing directory: {args.parse_dir}")
        count = chatbot.add_invoice_from_directory(args.parse_dir)
        if count > 0:
            chatbot.save_invoice_data()
    
    # Create sample data if no invoices exist and no parsing was requested
    if not chatbot.invoices and not args.parse_file and not args.parse_dir:
        print("Creating sample invoice data...")
        sample_data = [
            {
                "vendor": "Amazon",
                "invoice_number": "INV-0012",
                "invoice_date": "2025-08-20",
                "due_date": "2025-09-05",
                "total": 2450.00,
                "description": "AWS Cloud Services"
            },
            {
                "vendor": "Microsoft",
                "invoice_number": "INV-0043",
                "invoice_date": "2025-08-25",
                "due_date": "2025-09-10",
                "total": 3100.00,
                "description": "Azure Services"
            },
            {
                "vendor": "Google",
                "invoice_number": "INV-0087",
                "invoice_date": "2025-08-30",
                "due_date": "2025-09-15",
                "total": 1850.00,
                "description": "Google Cloud Platform"
            }
        ]
        
        chatbot.invoices = sample_data
        chatbot.save_invoice_data()
        print("Sample data created!")
    
    # Run interactive chatbot
    chatbot.run_interactive()


if __name__ == "__main__":
    main()