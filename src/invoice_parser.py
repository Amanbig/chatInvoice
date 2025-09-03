"""
Invoice Parser Module - Extract data from PDF files and images.
"""

import re
import os
from datetime import datetime
from typing import Dict, Any, Optional

# PDF parsing dependencies
try:
    import PyPDF2
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
    print("⚠️  PyPDF2 not available. Install with: pip install PyPDF2")

# OCR dependencies - completely optional
OCR_AVAILABLE = False
cv2 = None
pytesseract = None
np = None

try:
    from PIL import Image
    import pytesseract
    # Only import OpenCV if we really need it
    OCR_AVAILABLE = True
    print("✅ OCR available (without OpenCV - PIL only)")
except ImportError as e:
    print(f"⚠️  OCR not available: {e}")
    print("💡 PDF parsing will still work. Image parsing disabled.")


class InvoiceParser:
    """Parse invoices from PDF files and images using OCR."""
    
    def __init__(self):
        """Initialize the invoice parser with regex patterns."""
        self.patterns = {
            'vendor': [
                r'(?:from|vendor|company|bill\s+to)[:\s]+([A-Za-z\s&.,Inc]+)',
                r'([A-Za-z\s&.,Inc]{3,40})(?:\s+inc\.?|\s+corp\.?|\s+llc\.?|\s+ltd\.?)',
                r'^([A-Za-z\s&.,Inc]{3,40})',
            ],
            'invoice_number': [
                r'invoice\s*#?\s*:?\s*([A-Z0-9\-]+)',
                r'inv\s*#?\s*:?\s*([A-Z0-9\-]+)',
                r'#\s*([A-Z0-9\-]+)',
                r'number[:\s]+([A-Z0-9\-]+)',
            ],
            'invoice_date': [
                r'(?:invoice\s+date|date\s+issued|date)[:\s]+(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4})',
                r'(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4})',
            ],
            'due_date': [
                r'(?:due\s+date|payment\s+due|due)[:\s]+(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4})',
            ],
            'total': [
                r'(?:total|amount\s+due|balance\s+due)[:\s]*\$?([0-9,]+\.?\d{0,2})',
                r'\$([0-9,]+\.?\d{0,2})\s*(?:total|due)',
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
        """Extract text from image using OCR (PIL-based, no OpenCV)."""
        if not OCR_AVAILABLE:
            print("❌ OCR not available. Install with: pip install pytesseract Pillow")
            return ""
        
        try:
            # Use PIL instead of OpenCV to avoid NumPy issues
            from PIL import Image
            image = Image.open(image_path)
            
            # Convert to grayscale for better OCR
            if image.mode != 'L':
                image = image.convert('L')
            
            # Extract text using pytesseract
            text = pytesseract.image_to_string(image)
            return text
        except Exception as e:
            print(f"❌ Error processing image {image_path}: {e}")
            return ""
    
    def normalize_date(self, date_str: str) -> str:
        """Normalize date string to YYYY-MM-DD format."""
        formats = ['%m/%d/%Y', '%m-%d-%Y', '%m/%d/%y', '%m-%d-%y', '%Y-%m-%d']
        for fmt in formats:
            try:
                date_obj = datetime.strptime(date_str.strip(), fmt)
                return date_obj.strftime('%Y-%m-%d')
            except ValueError:
                continue
        return date_str
    
    def normalize_amount(self, amount_str: str) -> float:
        """Normalize amount string to float."""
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
        
        vendor = self.extract_field(text, 'vendor')
        if vendor:
            vendor = re.sub(r'[^\w\s&.,]', '', vendor).strip()
            vendor = re.sub(r'\s+(inc|corp|llc|ltd)\.?$', '', vendor, flags=re.IGNORECASE)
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
        print(f"📄 Parsing {file_path}...")
        
        if file_ext == '.pdf':
            text = self.extract_text_from_pdf(file_path)
        elif file_ext in ['.png', '.jpg', '.jpeg', '.tiff', '.bmp']:
            text = self.extract_text_from_image(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_ext}")
        
        if not text.strip():
            print("⚠️  No text extracted from file")
            return {}
        
        invoice_data = self.parse_invoice_text(text)
        if invoice_data:
            print(f"✅ Parsed: {invoice_data.get('vendor', 'Unknown')} - ${invoice_data.get('total', 0)}")
        else:
            print("⚠️  Could not extract invoice data")
        
        return invoice_data