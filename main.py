#!/usr/bin/env python3
"""
Main entry point for the Complete Invoice Chatbot.

This script provides a clean interface to the invoice chatbot functionality.
Run this file to start parsing invoices and chatting with them.
"""

import sys
import os

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from invoice_chatbot import main

if __name__ == "__main__":
    main()