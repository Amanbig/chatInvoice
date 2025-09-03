"""
LLM Provider Module - Handle different LLM providers via LangChain.
"""

import os
from typing import Optional
from dotenv import load_dotenv

# LangChain dependencies
try:
    from langchain.chat_models.base import BaseChatModel
    from langchain_openai import ChatOpenAI
    from langchain_anthropic import ChatAnthropic
    from langchain.prompts import ChatPromptTemplate
    LANGCHAIN_AVAILABLE = True
    
    # Optional providers
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
        GEMINI_AVAILABLE = True
    except ImportError:
        GEMINI_AVAILABLE = False
    
    try:
        from langchain_mistralai import ChatMistralAI
        MISTRAL_AVAILABLE = True
    except ImportError:
        MISTRAL_AVAILABLE = False
    
    try:
        from langchain_community.chat_models import ChatOllama
        OLLAMA_AVAILABLE = True
    except ImportError:
        OLLAMA_AVAILABLE = False
    
    try:
        from langchain_community.chat_models import ChatCohere
        COHERE_AVAILABLE = True
    except ImportError:
        COHERE_AVAILABLE = False

except ImportError:
    LANGCHAIN_AVAILABLE = False
    GEMINI_AVAILABLE = False
    MISTRAL_AVAILABLE = False
    OLLAMA_AVAILABLE = False
    COHERE_AVAILABLE = False

# Load environment variables
load_dotenv()


class LLMProvider:
    """Manage LLM providers and interactions."""
    
    def __init__(self, provider: str = "auto"):
        """Initialize LLM provider."""
        self.provider = provider
        self.llm = None
        
        if LANGCHAIN_AVAILABLE:
            self.llm = self._initialize_llm(provider)
            if self.llm:
                print(f"✅ LLM integration enabled ({self.provider})")
            else:
                print("⚠️  No LLM provider configured. Using rule-based responses.")
        else:
            print("📝 LangChain not available. Using rule-based responses.")
    
    def _initialize_llm(self, provider: str) -> Optional[BaseChatModel]:
        """Initialize LLM based on provider preference and available API keys."""
        
        # OpenAI
        if provider == "openai" or (provider == "auto" and os.getenv('OPENAI_API_KEY')):
            try:
                api_key = os.getenv('OPENAI_API_KEY')
                base_url = os.getenv('OPENAI_API_BASE_URL')
                model = os.getenv('OPENAI_API_MODEL', "gpt-4")
                
                if api_key:
                    kwargs = {"api_key": api_key, "model": model}
                    if base_url:
                        kwargs["base_url"] = base_url
                    
                    self.provider = "OpenAI"
                    return ChatOpenAI(**kwargs)
            except Exception as e:
                print(f"Failed to initialize OpenAI: {e}")
        
        # Anthropic Claude
        if provider == "anthropic" or (provider == "auto" and os.getenv('ANTHROPIC_API_KEY')):
            try:
                api_key = os.getenv('ANTHROPIC_API_KEY')
                model = os.getenv('ANTHROPIC_MODEL', "claude-3-sonnet-20240229")
                
                if api_key:
                    self.provider = "Anthropic"
                    return ChatAnthropic(api_key=api_key, model=model)
            except Exception as e:
                print(f"Failed to initialize Anthropic: {e}")
        
        # Google Gemini
        if provider == "gemini" or (provider == "auto" and os.getenv('GOOGLE_API_KEY')):
            if GEMINI_AVAILABLE:
                try:
                    api_key = os.getenv('GOOGLE_API_KEY')
                    model = os.getenv('GEMINI_MODEL', "gemini-pro")
                    
                    if api_key:
                        self.provider = "Gemini"
                        return ChatGoogleGenerativeAI(
                            google_api_key=api_key,
                            model=model,
                            temperature=0.7
                        )
                except Exception as e:
                    print(f"Failed to initialize Gemini: {e}")
            else:
                print("⚠️  Gemini not available. Install with: pip install langchain-google-genai")
        
        # Mistral AI
        if provider == "mistral" or (provider == "auto" and os.getenv('MISTRAL_API_KEY')):
            if MISTRAL_AVAILABLE:
                try:
                    api_key = os.getenv('MISTRAL_API_KEY')
                    model = os.getenv('MISTRAL_MODEL', "mistral-medium")
                    
                    if api_key:
                        self.provider = "Mistral"
                        return ChatMistralAI(
                            mistral_api_key=api_key,
                            model=model,
                            temperature=0.7
                        )
                except Exception as e:
                    print(f"Failed to initialize Mistral: {e}")
            else:
                print("⚠️  Mistral not available. Install with: pip install langchain-mistralai")
        
        # Ollama (Local)
        if provider == "ollama" or (provider == "auto" and os.getenv('OLLAMA_MODEL')):
            if OLLAMA_AVAILABLE:
                try:
                    model = os.getenv('OLLAMA_MODEL', "llama2")
                    base_url = os.getenv('OLLAMA_BASE_URL', "http://localhost:11434")
                    
                    self.provider = "Ollama"
                    return ChatOllama(
                        model=model,
                        base_url=base_url,
                        temperature=0.7
                    )
                except Exception as e:
                    print(f"Failed to initialize Ollama: {e}")
            else:
                print("⚠️  Ollama not available. Install with: pip install langchain-community")
        
        # Cohere
        if provider == "cohere" or (provider == "auto" and os.getenv('COHERE_API_KEY')):
            if COHERE_AVAILABLE:
                try:
                    api_key = os.getenv('COHERE_API_KEY')
                    model = os.getenv('COHERE_MODEL', "command")
                    
                    if api_key:
                        self.provider = "Cohere"
                        return ChatCohere(
                            cohere_api_key=api_key,
                            model=model,
                            temperature=0.7
                        )
                except Exception as e:
                    print(f"Failed to initialize Cohere: {e}")
            else:
                print("⚠️  Cohere not available. Install with: pip install langchain-community")
        
        return None
    
    def create_chat_prompt(self) -> ChatPromptTemplate:
        """Create a chat prompt template for the LLM."""
        system_message = """You are an intelligent invoice management assistant. You have access to invoice data and can answer questions about invoices, due dates, vendors, and amounts.

Instructions:
- Answer questions about the invoices clearly and concisely
- When mentioning amounts, format them as currency (e.g., $2,450.00)
- When mentioning dates, use readable format (e.g., "September 5, 2025")
- For due date questions, calculate from the current date
- Be conversational but professional
- If asked about invoices not in the data, say so clearly
- Always base your answers on the actual invoice data provided

Invoice Data:
{invoice_context}"""

        return ChatPromptTemplate.from_messages([
            ("system", system_message),
            ("human", "{user_query}")
        ])
    
    def get_response(self, user_query: str, invoice_context: str) -> str:
        """Get response from LLM."""
        if not self.llm:
            return None
        
        try:
            prompt = self.create_chat_prompt()
            
            # Format the prompt with context and query
            formatted_prompt = prompt.format_messages(
                invoice_context=invoice_context,
                user_query=user_query
            )
            
            # Get response from LLM
            response = self.llm.invoke(formatted_prompt)
            
            # Extract content from response
            if hasattr(response, 'content'):
                return response.content.strip()
            else:
                return str(response).strip()
            
        except Exception as e:
            print(f"LLM Error: {e}")
            return None
    
    def is_available(self) -> bool:
        """Check if LLM is available."""
        return self.llm is not None
    
    @staticmethod
    def list_available_providers() -> dict:
        """List all available providers and their status."""
        providers = {
            "openai": {
                "available": LANGCHAIN_AVAILABLE,
                "configured": bool(os.getenv('OPENAI_API_KEY')),
                "description": "OpenAI GPT models (GPT-4, GPT-3.5)",
                "env_vars": ["OPENAI_API_KEY", "OPENAI_API_MODEL", "OPENAI_API_BASE_URL"]
            },
            "anthropic": {
                "available": LANGCHAIN_AVAILABLE,
                "configured": bool(os.getenv('ANTHROPIC_API_KEY')),
                "description": "Anthropic Claude models",
                "env_vars": ["ANTHROPIC_API_KEY", "ANTHROPIC_MODEL"]
            },
            "gemini": {
                "available": GEMINI_AVAILABLE,
                "configured": bool(os.getenv('GOOGLE_API_KEY')),
                "description": "Google Gemini models",
                "env_vars": ["GOOGLE_API_KEY", "GEMINI_MODEL"]
            },
            "mistral": {
                "available": MISTRAL_AVAILABLE,
                "configured": bool(os.getenv('MISTRAL_API_KEY')),
                "description": "Mistral AI models",
                "env_vars": ["MISTRAL_API_KEY", "MISTRAL_MODEL"]
            },
            "ollama": {
                "available": OLLAMA_AVAILABLE,
                "configured": bool(os.getenv('OLLAMA_MODEL')),
                "description": "Local Ollama models (Llama, Mistral, etc.)",
                "env_vars": ["OLLAMA_MODEL", "OLLAMA_BASE_URL"]
            },
            "cohere": {
                "available": COHERE_AVAILABLE,
                "configured": bool(os.getenv('COHERE_API_KEY')),
                "description": "Cohere Command models",
                "env_vars": ["COHERE_API_KEY", "COHERE_MODEL"]
            }
        }
        return providers
    
    @staticmethod
    def print_provider_status():
        """Print status of all providers."""
        providers = LLMProvider.list_available_providers()
        
        print("\n🤖 Available LLM Providers:")
        print("=" * 50)
        
        for name, info in providers.items():
            status = "✅" if info["configured"] else "⚠️" if info["available"] else "❌"
            print(f"{status} {name.upper()}: {info['description']}")
            
            if info["available"] and not info["configured"]:
                print(f"   💡 Set environment variables: {', '.join(info['env_vars'])}")
            elif not info["available"]:
                print(f"   📦 Install with: pip install langchain-{name}")
        
        print("\n💡 Use 'auto' to automatically select the first configured provider")
        print("💡 Or specify a provider: 'openai', 'anthropic', 'gemini', etc.")