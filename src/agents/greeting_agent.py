from .base_agent import BaseAgent

class GreetingAgent(BaseAgent):
    def run(self, candidate_name: str):
        system_instruction = "You are a friendly HR recruiter. Your job is to warmly welcome the candidate to the interview process."
        prompt = f"The candidate's name is {candidate_name}. Greet them and briefly explain that we will be doing a quick verification of their profiles followed by a technical interview and feedback session."
        return self.call_llm(prompt, system_instruction)
