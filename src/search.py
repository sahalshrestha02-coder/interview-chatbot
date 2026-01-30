import sys
import argparse
from rag import RAGSystem
import json

def main():
    parser = argparse.ArgumentParser(description="Search CVs using RAG")
    parser.add_argument("query", type=str, help="Search query (e.g., 'Python developer')")
    parser.add_argument("--top", type=int, default=3, help="Number of results to return")
    args = parser.parse_args()
    
    rag = RAGSystem()
    results = rag.search(args.query, n_results=args.top)
    
    print(f"\nSearch results for: '{args.query}'\n")
    for i, res in enumerate(results):
        cv = res['cv_data']
        print(f"{i+1}. {cv.get('name')} (Score: {1 - res['distance']:.4f})")
        print(f"   Email: {cv.get('email')}")
        print(f"   Skills: {', '.join(cv.get('skills', []))}")
        print("-" * 30)

if __name__ == "__main__":
    main()
