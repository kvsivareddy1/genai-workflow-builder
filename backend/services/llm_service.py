import os
from openai import OpenAI
import google.generativeai as genai
import requests
from typing import Optional, List

class LLMService:
    def __init__(self):
        # OpenAI setup
        openai_key = os.getenv("OPENAI_API_KEY")
        self.use_openai_mock = openai_key == "mock" or not openai_key or openai_key == "your_openai_api_key_here"
        
        if not self.use_openai_mock:
            self.openai_client = OpenAI(api_key=openai_key)
        
        # Gemini setup with safe fallback
        gemini_key = os.getenv("GEMINI_API_KEY")
        self.use_gemini = False
        
        if gemini_key and gemini_key != "your_gemini_api_key_here":
            try:
                genai.configure(api_key=gemini_key)
                self.gemini_model = genai.GenerativeModel('models/gemini-2.5-flash')
                self.use_gemini = True
                print("Gemini API initialized (gemini-2.5-flash)")
            except Exception as e:
                print(f"Gemini initialization failed: {str(e)}")
                print("Will use mock mode instead")
                self.use_gemini = False
        
        # SerpAPI
        self.serpapi_key = os.getenv("SERPAPI_KEY")
        
        # Determine which service to use
        if self.use_gemini:
            print("Using Gemini AI")
        elif not self.use_openai_mock:
            print("Using OpenAI")
        else:
            print("Using MOCK MODE")
    
    def generate_response(
        self,
        query: str,
        context: Optional[List[str]] = None,
        model: str = "models/gemini-2.5-flash",
        temperature: float = 0.7,
        custom_prompt: Optional[str] = None,
        use_web_search: bool = False
    ) -> str:
        """Generate response using available LLM"""
        try:
            # Build prompt with context
            full_prompt = self._build_prompt(query, context, custom_prompt, use_web_search)
            
            # Check if model is Gemini (starts with 'models/gemini' or 'gemini')
            if (model.startswith('models/gemini') or model.startswith('gemini')) and self.use_gemini:
                return self._generate_gemini_response(full_prompt, temperature, model)
            
            # Try OpenAI if model is GPT and available
            elif model.startswith('gpt') and not self.use_openai_mock:
                return self._generate_openai_response(query, context, model, temperature, custom_prompt, use_web_search)
            
            # If Gemini available as fallback
            elif self.use_gemini:
                return self._generate_gemini_response(full_prompt, temperature)
            
            # If OpenAI available as fallback
            elif not self.use_openai_mock:
                return self._generate_openai_response(query, context, 'gpt-3.5-turbo', temperature, custom_prompt, use_web_search)
            
            # Final fallback to mock
            else:
                return self._generate_mock_response(query, context)
                
        except Exception as e:
            print(f"LLM Error: {str(e)}")
            return self._generate_mock_response(query, context)
    
    def _build_prompt(self, query: str, context: Optional[List[str]], custom_prompt: Optional[str], use_web_search: bool) -> str:
        """Build complete prompt with context"""
        prompt_parts = []
        
        # System prompt
        system_prompt = custom_prompt or "You are a helpful AI assistant."
        prompt_parts.append(system_prompt)
        
        # Add context if available
        if context and len(context) > 0:
            context_text = "\n\n".join(context)
            prompt_parts.append(f"\nContext from documents:\n{context_text}")
        
        # Add web search results if enabled
        if use_web_search and self.serpapi_key:
            try:
                search_results = self.web_search(query)
                if search_results:
                    prompt_parts.append(f"\nWeb search results:\n{search_results}")
            except Exception as e:
                print(f"Web search failed: {str(e)}")
        
        # Add user query
        prompt_parts.append(f"\nUser question: {query}")
        
        return "\n".join(prompt_parts)
    
    def _generate_gemini_response(self, prompt: str, temperature: float, model: str = 'models/gemini-2.5-flash') -> str:
        """Generate response using Gemini"""
        try:
            # Use specific model if provided and starts with 'models/', otherwise use default
            if model and model.startswith('models/gemini'):
                gemini_model = genai.GenerativeModel(model)
            else:
                gemini_model = self.gemini_model
            
            # Configure generation
            generation_config = genai.types.GenerationConfig(
                temperature=temperature,
                max_output_tokens=1000,
            )
            
            # Generate response
            response = gemini_model.generate_content(
                prompt,
                generation_config=generation_config
            )
            
            return response.text
        except Exception as e:
            raise Exception(f"Gemini API error: {str(e)}")
    
    def _generate_openai_response(
        self,
        query: str,
        context: Optional[List[str]],
        model: str,
        temperature: float,
        custom_prompt: Optional[str],
        use_web_search: bool
    ) -> str:
        """Generate response using OpenAI"""
        try:
            messages = []
            system_prompt = custom_prompt or "You are a helpful AI assistant."
            
            if context and len(context) > 0:
                context_text = "\n\n".join(context)
                system_prompt += f"\n\nContext from documents:\n{context_text}"
            
            if use_web_search and self.serpapi_key:
                try:
                    search_results = self.web_search(query)
                    if search_results:
                        system_prompt += f"\n\nWeb search results:\n{search_results}"
                except Exception as e:
                    print(f"Web search failed: {str(e)}")
            
            messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": query})
            
            response = self.openai_client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=1000
            )
            
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")
    
    def _generate_mock_response(self, query: str, context: Optional[List[str]] = None) -> str:
        """Mock response for testing without API"""
        query_lower = query.lower()
        
        # Context-based responses
        if context and len(context) > 0:
            return f"Based on the uploaded documents, I found relevant information about '{query}':\n\n{context[0][:300]}...\n\n(Mock response - Add Gemini or OpenAI API key for real AI responses)"
        
        # Different responses based on query keywords
        if any(word in query_lower for word in ["joke", "funny", "laugh"]):
            return "Why don't scientists trust atoms? Because they make up everything! \n\n(Mock response - Add GEMINI_API_KEY in .env for real AI responses)"
        
        elif any(word in query_lower for word in ["hello", "hi", "hey"]):
            return "Hello! I'm your GenAI assistant running in MOCK MODE.\n\nTo get real AI responses:\n1. Add GEMINI_API_KEY to .env (FREE from Google AI Studio)\n2. Or add OPENAI_API_KEY\n3. Restart backend\n\nHow can I help you?"
        
        elif any(word in query_lower for word in ["what", "how", "why", "when", "where"]):
            return f"You asked: '{query}'\n\n Mock Response Active\n\nYour workflow is working perfectly! To enable real AI:\n\n Option 1 (FREE): Get Gemini API key from https://aistudio.google.com/app/apikey\n Option 2: Use OpenAI API key\n\nAdd to .env and restart backend!"
        
        else:
            return f"Query received: '{query}'\n\n System Status:\n Workflow: Working\n Components: Connected\n Database: Storing logs\n  AI Mode: Mock (Add API key for real responses)\n\nGet free Gemini API: https://aistudio.google.com/app/apikey"
    
    def web_search(self, query: str, num_results: int = 3) -> str:
        """Search the web using SerpAPI"""
        try:
            if not self.serpapi_key or self.serpapi_key == "your_serpapi_key_here":
                return ""
            
            url = "https://serpapi.com/search"
            params = {
                "q": query,
                "api_key": self.serpapi_key,
                "num": num_results
            }
            
            response = requests.get(url, params=params)
            data = response.json()
            
            results = []
            if "organic_results" in data:
                for result in data["organic_results"][:num_results]:
                    title = result.get("title", "")
                    snippet = result.get("snippet", "")
                    results.append(f"{title}: {snippet}")
            
            return "\n".join(results)
        except Exception as e:
            print(f"SerpAPI error: {str(e)}")
            return ""