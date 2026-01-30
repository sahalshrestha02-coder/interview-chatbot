import os
import json
from PyPDF2 import PdfReader
from docx import Document
from google import genai
from pydantic import BaseModel
from typing import List
import dotenv

dotenv.load_dotenv()

class CVData(BaseModel):
    name: str
    email: str
    phone: str
    github_url: str = None
    skills: List[str]
    experience: List[str]

class CVParser:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables.")
        
        self.client = genai.Client(api_key=self.api_key)
        self.model_name = "gemini-2.0-flash"

    def extract_text_from_pdf(self, file_path):
        text = ""
        try:
            reader = PdfReader(file_path)
            for page in reader.pages:
                text += page.extract_text()
        except Exception as e:
            print(f"Error reading PDF {file_path}: {e}")
        return text

    def extract_text_from_docx(self, file_path):
        text = ""
        try:
            doc = Document(file_path)
            for para in doc.paragraphs:
                text += para.text + "\n"
        except Exception as e:
            print(f"Error reading DOCX {file_path}: {e}")
        return text

    def extract_text_from_txt(self, file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"Error reading TXT {file_path}: {e}")
            return ""

    def parse(self, file_path):
        ext = os.path.splitext(file_path)[1].lower()
        if ext == '.pdf':
            text = self.extract_text_from_pdf(file_path)
        elif ext == '.docx':
            text = self.extract_text_from_docx(file_path)
        elif ext == '.txt':
            text = self.extract_text_from_txt(file_path)
        else:
            print(f"Unsupported file format: {ext}")
            return None

        return self.extract_info_llm(text)

    def extract_info_llm(self, text):
        prompt = f"Extract structured data from the following CV text. If you find a GitHub URL, include it in the 'github_url' field:\n\n{text}"

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config={
                    'response_mime_type': 'application/json',
                    'response_schema': CVData,
                }
            )
            return json.loads(response.text)
        except Exception as e:
            print(f"Error calling Gemini API: {e}")
            return {
                "name": "Error",
                "email": "Error",
                "phone": "Error",
                "skills": [],
                "experience": [str(e)]
            }
