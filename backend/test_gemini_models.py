import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

def test_gemini_models():
    """List all available Gemini models"""
    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key or api_key == "your_gemini_api_key_here":
            print("No valid GEMINI_API_KEY found in .env")
            return
        
        genai.configure(api_key=api_key)
        
        print(" Fetching available Gemini models...\n")
        
        models = genai.list_models()
        
        print("Available Models:\n")
        for model in models:
            if 'generateContent' in model.supported_generation_methods:
                print(f"✓ {model.name}")
                print(f"  Display Name: {model.display_name}")
                print(f"  Description: {model.description[:100]}...")
                print()

        print("\n Testing first available model...")
        for model in models:
            if 'generateContent' in model.supported_generation_methods:
                try:
                    test_model = genai.GenerativeModel(model.name)
                    response = test_model.generate_content("Say 'Hello!'")
                    print(f"\n SUCCESS with model: {model.name}")
                    print(f"Response: {response.text}")
                    return model.name
                except Exception as e:
                    print(f" Failed with {model.name}: {str(e)}")
                    continue
                    
    except Exception as e:
        print(f" Error: {str(e)}")
        return None

if __name__ == "__main__":
    working_model = test_gemini_models()
    if working_model:
        print(f"\n Use this model in llm_service.py:")
        print(f"   self.gemini_model = genai.GenerativeModel('{working_model}')")