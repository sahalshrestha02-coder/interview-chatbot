from .base_agent import BaseAgent

class FeedbackAgent(BaseAgent):
    def run(self, candidate_name: str, cv_data: dict, jd_text: str, research_data: str, interview_questions: str):
        system_instruction = "You are a senior hiring manager. Provide a final evaluation score and feedback for the candidate."
        prompt = f"""
        Candidate: {candidate_name}
        CV Data: {cv_data}
        Job Description: {jd_text}
        Research Findings: {research_data}
        Interview Questions Asked: {interview_questions}
        
        Provide:
        1. A score from 1-10.
        2. Strengths.
        3. Potential Concerns.
        4. Final Recommendation.
        """
        return self.call_llm(prompt, system_instruction)
