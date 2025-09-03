#!/usr/bin/env python3
"""
Advanced Invoice Parser - Can extract data from PDF and image invoices.

This module can:
- Extract text from PDF files using PyPDF2
- Extract text from images using OCR (Tesseract)
- Parse invoice data using regex patterns
- Convert extracted data to structured format
"""

import re
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
import os

try:
    import PyPDF2
    from PIL import Image
    import pytesseract
    import cv2
    import numpy as np
    PDF_AVAILABLE = True
    OCR_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Some dependencies not available: {e}")
    PDF_AVAILABLE = False
    OCR_AVAILABLE = False


class InvoiceParser:
    def __init__(self):
        """Initialize the invoice parser."""
        # Common patterns for invoice fields
        self.patterns = {
            'vendor': [
                r'(?:from|vendor|company)[:\s]+([A-Za-z\s&.,]+)',
                r'([A-Za-z\s&.,]+)(?:\s+inc\.?|\s+corp\.?|\s+llc\.?)',
                r'^([A-Za-z\s&.,]{3,30})',  # First line often contains vendor
            ],
            'invoice_number': [
                r'invoice\s*#?\s*:?\s*([A-Z0-9\-]+)',
                r'inv\s*#?\s*:?\s*([A-Z0-9\-]+)',
                r'#\s*([A-Z0-9\-]+)',
            ],
            'invoice_date': [
                r'(?:invoice\s+date|date)[:\s]+(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4})',
                r'(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4})',
            ],
            'due_date': [
                r'(?:due\s+date|payment\s+due)[:\s]+(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4})',
                r'due[:\s]+(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4})',
            ],
            'total': [
                r'(?:total|amount\s+due)[:\s]*\$?([0-9,]+\.?\d{0,2})',
                r'\$([0-9,]+\.?\d{0,2})\s*$',
                r'([0-9,]+\.?\d{0,2})\s*total',
            ]
        }
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF file."""
        if not PDF_AVAILABLE:
            raise ImportError("PyPDF2 not available. Install with: pip install PyPDF2")
        
        text = ""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            print(f"Error reading PDF {pdf_path}: {e}")
        
        return text
    
    def extract_text_from_image(self, image_path: str) -> str:
        """Extract text from image using OCR."""
        if not OCR_AVAILABLE:
            raise ImportError("OCR dependencies not available. Install with: pip install pytesseract opencv-python")
        
        try:
            # Read image
            image = cv2.imread(image_path)
            
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Apply threshold to get better OCR results
            _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Extract text using pytesseract
            text = pytesseract.image_to_string(thresh)
            
            return text
        except Exception as e:
            print(f"Error processing image {image_path}: {e}")
            return ""
    
    def normalize_date(self, date_str: str) -> str:
        """Normalize date string to YYYY-MM-DD format."""
        # Common date formats
        formats = [
            '%m/%d/%Y', '%m-%d-%Y', '%m/%d/%y', '%m-%d-%y',
            '%d/%m/%Y', '%d-%m-%Y', '%d/%m/%y', '%d-%m-%y',
            '%Y-%m-%d', '%Y/%m/%d'
        ]
        
        for fmt in formats:
            try:
                date_obj = datetime.strptime(date_str.strip(), fmt)
                return date_obj.strftime('%Y-%m-%d')
            except ValueError:
                continue
        
        # If no format matches, return original
        return date_str
    
    def normalize_amount(self, amount_str: str) -> float:
        """Normalize amount string to float."""
        # Remove currency symbols and spaces
        clean_amount = re.sub(r'[,$\s]', '', amount_str)
        try:
            return float(clean_amount)
        except ValueError:
            return 0.0
    
    def extract_field(self, text: str, field_name: str) -> Optional[str]:
        """Extract a specific field from text using regex patterns."""
        patterns = self.patterns.get(field_name, [])
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                return match.group(1).strip()
        
        return None
    
    def parse_invoice_text(self, text: str) -> Dict[str, Any]:
        """Parse invoice data from extracted text."""
        invoice_data = {}
        
        # Extract each field
        vendor = self.extract_field(text, 'vendor')
        if vendor:
            # Clean up vendor name
            vendor = re.sub(r'[^\w\s&.,]', '', vendor).strip()
            invoice_data['vendor'] = vendor
        
        invoice_number = self.extract_field(text, 'invoice_number')
        if invoice_number:
            invoice_data['invoice_number'] = invoice_number.upper()
        
        invoice_date = self.extract_field(text, 'invoice_date')
        if invoice_date:
            invoice_data['invoice_date'] = self.normalize_date(invoice_date)
        
        due_date = self.extract_field(text, 'due_date')
        if due_date:
            invoice_data['due_date'] = self.normalize_date(due_date)
        
        total = self.extract_field(text, 'total')
        if total:
            invoice_data['total'] = self.normalize_amount(total)
        
        return invoice_data
    
    def parse_invoice_file(self, file_path: str) -> Dict[str, Any]:
        """Parse invoice from file (PDF or image)."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext == '.pdf':
            text = self.extract_text_from_pdf(file_path)
        elif file_ext in ['.png', '.jpg', '.jpeg', '.tiff', '.bmp']:
            text = self.extract_text_from_image(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_ext}")
        
        return self.parse_invoice_text(text)
    
    def create_sample_invoice_text(self) -> List[str]:
        """Create sample invoice text for testing."""
        samples = [
            """
            INVOICE
            
            Amazon Web Services
            123 Cloud Street
            Seattle, WA 98101
            
            Invoice #: INV-0012
            Invoice Date: 08/20/2025
            Due Date: 09/05/2025
            
            Description               Amount
            EC2 Instances            $1,200.00
            S3 Storage               $   450.00
            Data Transfer            $   800.00
            
            TOTAL: $2,450.00
            """,
            
            """
            Microsoft Corporation
            One Microsoft Way
            Redmond, WA 98052
            
            INVOICE INV-0043
            Date: 08/25/2025
            Payment Due: 09/10/2025
            
            Azure Services           $2,100.00
            Office 365 Licenses      $1,000.00
            
            Total Amount Due: $3,100.00
            """,
            
            """
            Google LLC
            1600 Amphitheatre Parkway
            Mountain View, CA 94043
            
            Invoice Number: INV-0087
            Invoice Date: 08/30/2025
            Due Date: 09/15/2025
            
            Google Cloud Platform    $1,850.00
            
            TOTAL: $1,850.00
            """
        ]
        
        return samples


def demo_parser():
    """Demonstrate the invoice parser with sample data."""
    parser = InvoiceParser()
    
    print("=== Invoice Parser Demo ===\n")
    
    # Get sample invoice texts
    sample_texts = parser.create_sample_invoice_text()
    
    parsed_invoices = []
    
    for i, text in enumerate(sample_texts, 1):
        print(f"Parsing Sample Invoice {i}:")
        print("-" * 40)
        
        # Parse the invoice
        invoice_data = parser.parse_invoice_text(text)
        
        if invoice_data:
            print("Extracted data:")
            for key, value in invoice_data.items():
                print(f"  {key}: {value}")
            
            parsed_invoices.append(invoice_data)
        else:
            print("  No data extracted")
        
        print()
    
    # Save parsed invoices to JSON
    if parsed_invoices:
        output_file = "parsed_invoices.json"
        with open(output_file, 'w') as f:
            json.dump(parsed_invoices, f, indent=2)
        print(f"Saved {len(parsed_invoices)} parsed invoices to {output_file}")


if __name__ == "__main__":
    demo_parser()
