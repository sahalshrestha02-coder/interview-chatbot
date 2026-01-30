from .base_agent import BaseAgent
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rag import RAGSystem

class InterviewingAgent(BaseAgent):
    def __init__(self):
        super().__init__()
        self.rag = RAGSystem()

    def run(self, cv_data: dict, jd_text: str, chat_history: list = None):
        """
        Conducts one turn of the interview.
        chat_history: list of dicts with 'role' and 'text'
        """
        system_instruction = f"""
        You are a senior technical interviewer. Your goal is to conduct a deep, one-turn-at-a-time interview.
        Context:
        Candidate CV: {cv_data}
        Job requirements: {jd_text}
        
        Guidelines:
        1. Ask exactly ONE technical or behavioral question at a time.
        2. Listen to the candidate's response (if provided in history).
        3. Provide helpful follow-up questions if the previous answer was vague or incomplete.
        4. Move through technical skills listed in the CV.
        5. If you have gathered enough information (after ~5 turns), explicitly state "INTERVIEW_COMPLETE".
        """
        
        # Prepare the prompt for the current turn
        if not chat_history:
            prompt = "Start the interview by asking the first technical question based on the CV and JD."
        else:
            # We want the LLM to see the previous dialogue
            prompt = f"Based on our conversation history: {chat_history[-2:] if len(chat_history) > 2 else chat_history}, ask the next relevant interview question or a follow-up."

        return self.call_llm(prompt, system_instruction)
