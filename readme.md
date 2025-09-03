# Invoice Chatbot with LLM Integration

A sophisticated chatbot that can read invoices and answer questions using Large Language Models (LLM). The system supports both OpenAI GPT integration for natural language responses and rule-based fallback processing.

## Features

- **LLM Integration**: Natural language processing with OpenAI GPT-3.5/4
- **Invoice Parsing**: Extract data from PDF and image invoices using OCR
- **Conversational AI**: Natural, context-aware responses to invoice queries
- **Fallback System**: Rule-based responses when LLM is unavailable
- **Interactive CLI**: Easy-to-use command line interface
- **Sample Data**: Includes sample invoices for testing

## Installation

1. **Clone or download** this project to your local machine.

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Tesseract OCR** (required for image processing):
   - **Windows**: Download from https://github.com/UB-Mannheim/tesseract/wiki
   - **macOS**: `brew install tesseract`
   - **Linux**: `sudo apt-get install tesseract-ocr`

## Quick Start

### Setting Up LLM Integration (Recommended)

1. **Get an OpenAI API key**:
   ```
   Visit: https://platform.openai.com/api-keys
   Create a new API key (starts with 'sk-...')
   ```

2. **Configure environment**:
   ```bash
   # Copy the example environment file
   cp .env.example .env
   
   # Edit .env and add your API key
   OPENAI_API_KEY=your_actual_api_key_here
   ```

### Running the LLM-Powered Chatbot

```bash
python llm_chatbot_invoice.py
```

This will start an intelligent chatbot that uses GPT for natural language responses.

### Running the Basic Chatbot (Fallback)

```bash
python chatbot_invoice.py
```

This runs the rule-based chatbot without LLM integration.

### Example Questions and LLM Responses

**Q: How many invoices are due in the next 7 days?**
```
🤖 LLM: Based on the current date, 2 invoices are due in the next 7 days. 
The Amazon invoice for $2,450.00 is due on September 5, 2025, and the 
Microsoft invoice for $3,100.00 is due on September 10, 2025. You should 
prioritize these payments to avoid any late fees.
```

**Q: What's the total amount from Amazon?**
```
🤖 LLM: The total value of the invoice from Amazon is $2,450.00. This invoice 
(INV-0012) is for AWS Cloud Services including EC2, S3, and Data Transfer, 
and it's due on September 5, 2025.
```

**Q: Which vendors have high-value invoices?**
```
🤖 LLM: Looking at your invoices, Microsoft has the highest-value invoice at 
$3,100.00 for Azure Services and Office 365 Licenses, followed by Amazon at 
$2,450.00 for AWS Cloud Services. Both of these are over $2,000 and should 
be considered high-value invoices requiring priority attention.
```

**Q: What invoices should I prioritize paying first?**
```
🤖 LLM: I recommend prioritizing in this order: 
1. Amazon ($2,450.00) - due September 5, 2025 (most urgent)
2. Microsoft ($3,100.00) - due September 10, 2025 (highest amount)
3. Google ($1,850.00) - due September 15, 2025 (lowest priority)

The Amazon invoice should be your top priority since it's due soonest.
```

## Advanced Features

### Parsing Invoice Files

You can also parse invoices from PDF or image files:

```bash
python invoice_parser.py
```

This will demonstrate parsing sample invoice text and extracting structured data.

### Adding Your Own Invoices

1. **JSON Format**: Edit `sample_invoices.json` to add more invoices:
   ```json
   [
     {
       "vendor": "Your Vendor",
       "invoice_number": "INV-001",
       "invoice_date": "2025-09-01",
       "due_date": "2025-09-30",
       "total": 1500.00
     }
   ]
   ```

2. **PDF/Image Files**: Place your invoice files in the project directory and use the parser:
   ```python
   from invoice_parser import InvoiceParser
   
   parser = InvoiceParser()
   invoice_data = parser.parse_invoice_file("your_invoice.pdf")
   print(invoice_data)
   ```

## Project Structure

```
├── llm_chatbot_invoice.py      # Main LLM-powered chatbot script
├── chatbot_invoice.py          # Basic rule-based chatbot
├── invoice_parser.py           # Advanced parser for PDF/images
├── invoice_chatbot_demo.ipynb  # Interactive Jupyter notebook
├── sample_invoices.json        # Sample invoice data
├── test_llm_chatbot.py         # Test script for LLM chatbot
├── test_chatbot.py             # Test script for basic chatbot
├── .env.example                # Environment variables template
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Sample Data

The system includes three sample invoices:

1. **Amazon** - INV-0012 - $2,450.00 (due Sept 5, 2025)
2. **Microsoft** - INV-0043 - $3,100.00 (due Sept 10, 2025)
3. **Google** - INV-0087 - $1,850.00 (due Sept 15, 2025)

## Supported Query Types

The LLM-powered chatbot can handle various types of natural language questions:

1. **Due Date Queries**:
   - "How many invoices are due in the next X days?"
   - "What invoices should I pay first?"
   - "Which invoices are overdue?"

2. **Vendor Queries**:
   - "What's the total from [vendor]?"
   - "Tell me about the [vendor] invoice"
   - "Which vendor has the highest invoice?"

3. **Amount Queries**:
   - "Which vendors have invoices over $X?"
   - "What's our total outstanding amount?"
   - "Show me high-value invoices"

4. **General Queries**:
   - "List all invoices"
   - "Give me a summary of all payments"
   - "What's the status of our invoices?"

5. **Conversational Queries**:
   - "Which invoice should I prioritize?"
   - "Help me understand my payment obligations"
   - "What's the most urgent invoice?"

## Technical Details

### Dependencies

- **openai**: GPT model integration for natural language processing
- **python-dotenv**: Environment variable management for API keys
- **opencv-python**: Image processing for OCR
- **pytesseract**: OCR text extraction from images
- **Pillow**: Image manipulation
- **PyPDF2**: PDF text extraction
- **python-dateutil**: Date parsing and manipulation

### Invoice Data Format

```json
{
  "vendor": "string",
  "invoice_number": "string",
  "invoice_date": "YYYY-MM-DD",
  "due_date": "YYYY-MM-DD",
  "total": float
}
```

### OCR and PDF Parsing

The system can extract text from:
- PDF files using PyPDF2
- Images (PNG, JPG, TIFF, BMP) using Tesseract OCR
- Supports various invoice layouts and formats

## Limitations

1. **OCR Accuracy**: Text extraction from images depends on image quality
2. **Layout Variations**: Parser works best with standard invoice layouts
3. **Language**: Currently supports English invoices only
4. **Memory**: No persistent conversation memory between sessions

## Future Enhancements

- Integration with LLM APIs (OpenAI, etc.) for more complex queries
- Support for multiple languages
- Database storage for large invoice datasets
- Web interface
- Automatic vendor recognition
- Invoice validation and duplicate detection

## Troubleshooting

### Common Issues

1. **Tesseract not found**: Make sure Tesseract OCR is installed and in your PATH
2. **Poor OCR results**: Try improving image quality or resolution
3. **Date parsing errors**: Check that dates are in supported formats
4. **Import errors**: Ensure all dependencies are installed with `pip install -r requirements.txt`

### Getting Help

If you encounter issues:
1. Check that all dependencies are installed
2. Verify file paths are correct
3. Test with the provided sample data first
4. Check the console output for error messages

## License

This project is provided as-is for educational and demonstration purposes.
