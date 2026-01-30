import os
import requests
from .base_agent import BaseAgent

class WebResearchAgent(BaseAgent):
    def __init__(self):
        super().__init__()
        self.serper_key = os.getenv("SERPER_API_KEY")

    def search_web(self, query: str):
        if not self.serper_key or "your_serper" in self.serper_key:
            return "Serper API key not provided. Skipping real-time web research."
        
        url = "https://google.serper.dev/search"
        payload = {"q": query}
        headers = {
            'X-API-KEY': self.serper_key,
            'Content-Type': 'application/json'
        }
        
        try:
            response = requests.post(url, json=payload, headers=headers)
            return response.json()
        except Exception as e:
            return f"Search error: {e}"

    def run(self, candidate_name: str, skills: list, github_url: str = None):
        if github_url:
            query = f"{candidate_name} LinkedIn {github_url}"
            search_results = self.search_web(query)
            system_instruction = f"You are a technical researcher. Verify the candidate's GitHub profile at {github_url} and LinkedIn."
            prompt = f"Candidate: {candidate_name}. GitHub provided: {github_url}. Search Results: {search_results}. Summarize findings about this specific GitHub profile and any LinkedIn profile found."
        else:
            query = f"{candidate_name} LinkedIn GitHub {' '.join(skills[:3])}"
            search_results = self.search_web(query)
            system_instruction = "You are a technical researcher. Analyze search results to find LinkedIn or GitHub profiles for the candidate and summarize findings."
            prompt = f"Candidate: {candidate_name}. Search Results: {search_results}. Summarize if any profiles were found and if their skills align with the search results."
        
        return self.call_llm(prompt, system_instruction)
