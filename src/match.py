import os
from rag import RAGSystem
import json
import argparse

def main():
    parser = argparse.ArgumentParser(description="Match a Job Description against CVs")
    parser.add_argument("jd_file", type=str, help="Path to the Job Description file")
    args = parser.parse_args()
    
    if not os.path.exists(args.jd_file):
        print(f"File {args.jd_file} not found.")
        return
    
    with open(args.jd_file, 'r') as f:
        jd_text = f.read()
    
    rag = RAGSystem()
    print(f"Matching Job Description: {os.path.basename(args.jd_file)}...")
    results = rag.match_jd(jd_text, n_results=3)
    
    print("\nTop Matching Candidates:\n")
    for i, res in enumerate(results):
        cv = res['cv_data']
        score = 1 - res['distance']
        print(f"{i+1}. {cv.get('name')} (Match Score: {score:.4f})")
        print(f"   Skills: {', '.join(cv.get('skills', []))}")
        print("-" * 30)

if __name__ == "__main__":
    main()
