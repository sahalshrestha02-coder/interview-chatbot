import os
import argparse
from orchestrator import InterviewOrchestrator

def main():
    parser = argparse.ArgumentParser(description="Start an Agentic Interview Session")
    parser.add_argument("--cv", type=str, help="Filename of the parsed CV JSON in output/ folder (e.g., test_cv.json)")
    parser.add_argument("--jd", type=str, help="Path to the Job Description text file")
    
    args = parser.parse_args()
    
    cv_path = os.path.join("output", args.cv) if args.cv else "output/test_cv.json"
    jd_path = args.jd if args.jd else "jds/senior_software_engineer.txt"
    
    if not os.path.exists(cv_path):
        print(f"CV file not found: {cv_path}")
        return
    if not os.path.exists(jd_path):
        print(f"JD file not found: {jd_path}")
        return
        
    orchestrator = InterviewOrchestrator()
    orchestrator.start_interview_flow(cv_path, jd_path)

if __name__ == "__main__":
    main()
