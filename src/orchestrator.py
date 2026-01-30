import os
import json
from agents.greeting_agent import GreetingAgent
from agents.web_research_agent import WebResearchAgent
from agents.interviewing_agent import InterviewingAgent
from agents.feedback_agent import FeedbackAgent

class InterviewOrchestrator:
    def __init__(self):
        self.greeting_agent = GreetingAgent()
        self.research_agent = WebResearchAgent()
        self.interviewer_agent = InterviewingAgent()
        self.feedback_agent = FeedbackAgent()

    def start_interview_flow(self, cv_json_path: str, jd_text_path: str):
        print("\n--- Starting Agentic Interview Flow ---\n")
        
        # 1. Load Data
        with open(cv_json_path, 'r') as f:
            cv_data = json.load(f)
        with open(jd_text_path, 'r') as f:
            jd_text = f.read()
        
        candidate_name = cv_data.get("name", "Candidate")
        
        # 2. Greeting
        print("Agent: Greeting Agent is coming in...")
        greeting = self.greeting_agent.run(candidate_name)
        print(f"Greeting:\n{greeting}\n")
        
        # 3. Web Research
        print("Agent: Web Research Agent is coming in...")
        github_url = cv_data.get("github_url")
        if not github_url:
            print(f"\n[?] Orchestrator: I noticed {candidate_name}'s GitHub is missing from the CV.")
            github_url = input(f"Please provide a GitHub link for {candidate_name} (or press Enter to search generally): ").strip()
        
        skills = cv_data.get("skills", [])
        research = self.research_agent.run(candidate_name, skills, github_url=github_url if github_url else None)
        print(f"\nResearch Findings:\n{research}\n")
        
        # 4. Interviewing
        print("Agent: Interviewing Agent is coming in...")
        questions = self.interviewer_agent.run(cv_data, jd_text)
        print(f"Generated Interview Questions:\n{questions}\n")
        
        # 5. Feedback & Scoring
        print("Agent: Feedback & Scoring Agent is coming in...")
        evaluation = self.feedback_agent.run(candidate_name, cv_data, jd_text, research, questions)
        print(f"Final Evaluation:\n{evaluation}\n")
        
        print("--- Interview Flow Complete ---\n")
        return evaluation

if __name__ == "__main__":
    # Example usage
    orchestrator = InterviewOrchestrator()
    orchestrator.start_interview_flow("output/test_cv.json", "jds/senior_software_engineer.txt")
