import os
import json
import chromadb
from google import genai
import dotenv
from typing import List, Dict

dotenv.load_dotenv()

class RAGSystem:
    def __init__(self, collection_name="cv_collection"):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables.")
        
        self.client = genai.Client(api_key=self.api_key)
        self.chroma_client = chromadb.PersistentClient(path="./chroma_db")
        self.collection = self.chroma_client.get_or_create_collection(name=collection_name)
        self.model_name = "text-embedding-004"

    def get_embedding(self, text: str) -> List[float]:
        try:
            response = self.client.models.embed_content(
                model=self.model_name,
                contents=text
            )
            return response.embeddings[0].values
        except Exception as e:
            print(f"Error generating embedding: {e}")
            return []

    def ingest_cvs(self, output_dir: str):
        files = [f for f in os.listdir(output_dir) if f.endswith(".json")]
        
        for filename in files:
            file_path = os.path.join(output_dir, filename)
            with open(file_path, 'r') as f:
                cv_data = json.load(f)
            
            # Create a string representation for embedding
            content_to_embed = f"Name: {cv_data.get('name')}\n"
            content_to_embed += f"Skills: {', '.join(cv_data.get('skills', []))}\n"
            content_to_embed += f"Experience: {' '.join(cv_data.get('experience', []))}"
            
            embedding = self.get_embedding(content_to_embed)
            
            if embedding:
                self.collection.add(
                    embeddings=[embedding],
                    documents=[json.dumps(cv_data)],
                    metadatas=[{"filename": filename, "name": cv_data.get("name")}],
                    ids=[filename]
                )
                print(f"Ingested {filename}")

    def search(self, query: str, n_results: int = 3) -> List[Dict]:
        query_embedding = self.get_embedding(query)
        if not query_embedding:
            return []
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
        
        formatted_results = []
        for i in range(len(results['documents'][0])):
            formatted_results.append({
                "cv_data": json.loads(results['documents'][0][i]),
                "distance": results['distances'][0][i]
            })
        
        return formatted_results

    def match_jd(self, jd_text: str, n_results: int = 3) -> List[Dict]:
        # You could parse the JD first, or just embed the whole text
        return self.search(jd_text, n_results=n_results)
