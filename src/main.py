import os
import json
import sys
import time
from parser import CVParser

def main():
    cv_dir = "cvs"
    output_dir = "output"
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    parser = CVParser()
    
    files = [f for f in os.listdir(cv_dir) if os.path.isfile(os.path.join(cv_dir, f))]
    
    if not files:
        print("No files found in cvs/ directory.")
        return

    for filename in files:
        file_path = os.path.join(cv_dir, filename)
        print(f"Processing {filename}...")
        
        result = parser.parse(file_path)
        
        if result:
            output_filename = os.path.splitext(filename)[0] + ".json"
            output_path = os.path.join(output_dir, output_filename)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=4)
            
            print(f"Saved result to {output_path}")
        else:
            print(f"Failed to parse {filename}")
        
        # Add a delay to avoid rate limits
        time.sleep(2)

if __name__ == "__main__":
    main()
