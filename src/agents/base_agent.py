import os
from google import genai
import dotenv

dotenv.load_dotenv()

class BaseAgent:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables.")
        self.client = genai.Client(api_key=self.api_key)
        self.model_name = "gemini-2.0-flash"

    def call_llm(self, prompt: str, system_instruction: str = "") -> str:
        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config={'system_instruction': system_instruction} if system_instruction else None
            )
            return response.text
        except Exception as e:
            print(f"Error in LLM call: {e}")
            return f"Error: {e}"
