from rag import RAGSystem
import os

def main():
    output_dir = "output"
    if not os.path.exists(output_dir):
        print("Output directory does not exist. Run the parser first.")
        return
    
    rag = RAGSystem()
    print("Starting CV ingestion into RAG system...")
    rag.ingest_cvs(output_dir)
    print("Ingestion complete.")

if __name__ == "__main__":
    main()
