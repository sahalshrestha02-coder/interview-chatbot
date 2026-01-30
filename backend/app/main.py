import os
import shutil
import json
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import sys

# Add src to path to import existing modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../src")))

from parser import CVParser
from rag import RAGSystem
from orchestrator import InterviewOrchestrator

app = FastAPI(title="CV Agentic Interview API")

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Directories
UPLOAD_DIR = "cvs"
OUTPUT_DIR = "output"
JD_DIR = "jds"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(JD_DIR, exist_ok=True)

# Initialize Parser and RAG
parser = CVParser()
rag = RAGSystem()
orchestrator = InterviewOrchestrator()

@app.get("/")
async def root():
    return {"message": "CV Agentic Interview API is running"}

@app.post("/upload-cv")
async def upload_cv(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Parse CV
    try:
        parsed_data = parser.parse(file_path)
        output_filename = os.path.splitext(file.filename)[0] + ".json"
        output_path = os.path.join(OUTPUT_DIR, output_filename)
        
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(parsed_data, f, indent=4)
        
        # Ingest into RAG
        rag.ingest_cvs(OUTPUT_DIR)
        
        return {"message": "CV uploaded and indexed", "data": parsed_data, "filename": output_filename}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/jds")
async def list_jds():
    files = [f for f in os.listdir(JD_DIR) if f.endswith(".txt")]
    return {"jds": files}

@app.get("/cvs")
async def list_cvs():
    files = [f for f in os.listdir(OUTPUT_DIR) if f.endswith(".json")]
    return {"cvs": files}

@app.post("/match")
async def match_jd(jd_filename: str):
    jd_path = os.path.join(JD_DIR, jd_filename)
    if not os.path.exists(jd_path):
        raise HTTPException(status_code=404, detail="JD not found")
    
    with open(jd_path, "r") as f:
        jd_text = f.read()
    
    results = rag.match_jd(jd_text)
    return {"results": results}

# In-memory session store (In production, use Redis/DB)
interview_sessions = {}

@app.post("/start-interview")
async def start_interview(cv_filename: str, jd_filename: str):
    cv_path = os.path.join(OUTPUT_DIR, cv_filename)
    jd_path = os.path.join(JD_DIR, jd_filename)
    
    if not os.path.exists(cv_path) or not os.path.exists(jd_path):
        raise HTTPException(status_code=404, detail="CV or JD not found")
    
    with open(cv_path, 'r') as f:
        cv_data = json.load(f)
    with open(jd_path, 'r') as f:
        jd_text = f.read()
        
    candidate_name = cv_data.get("name", "Candidate")
    
    # Initialize session state
    session_id = f"{cv_filename}_{jd_filename}"
    interview_sessions[session_id] = {
        "cv_data": cv_data,
        "jd_text": jd_text,
        "history": [],
        "research": "Pending",
        "stage": "greeting"
    }

    # Trigger Greeting
    greeting = orchestrator.greeting_agent.run(candidate_name)
    interview_sessions[session_id]["history"].append({"role": "agent", "text": greeting})
    
    return {
        "session_id": session_id,
        "candidate_name": candidate_name,
        "greeting": greeting,
        "requires_github": not cv_data.get("github_url")
    }

@app.post("/submit-github")
async def submit_github(session_id: str, github_url: str):
    if session_id not in interview_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Perform research (Sync in this simple example)
    session = interview_sessions[session_id]
    research = orchestrator.research_agent.run(session["cv_data"].get("name"), session["cv_data"].get("skills"), github_url=github_url)
    session["research"] = research
    session["stage"] = "interview"
    
    # Get first question
    first_question = orchestrator.interviewer_agent.run(session["cv_data"], session["jd_text"], [])
    session["history"].append({"role": "agent", "text": first_question})
    
    return {"message": "GitHub verified", "research": research, "first_question": first_question}

@app.post("/chat-turn")
async def chat_turn(session_id: str, user_message: str):
    if session_id not in interview_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = interview_sessions[session_id]
    session["history"].append({"role": "user", "text": user_message})
    
    # Call Interviewer for follow up
    response = orchestrator.interviewer_agent.run(session["cv_data"], session["jd_text"], session["history"])
    session["history"].append({"role": "agent", "text": response})
    
    if "INTERVIEW_COMPLETE" in response:
        session["stage"] = "feedback"
        # Combine all history for feedback
        transcript = "\n".join([f"{m['role']}: {m['text']}" for m in session["history"]])
        evaluation = orchestrator.feedback_agent.run(
            session["cv_data"].get("name"),
            session["cv_data"],
            session["jd_text"],
            session["research"],
            transcript
        )
        return {"response": response, "stage": "feedback", "evaluation": evaluation}
        
    return {"response": response, "stage": "interview"}
