import csv
import json
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# Check for API key
api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    print("ERROR: GROQ_API_KEY not found in environment or .env file.")
    print("Please add GROQ_API_KEY=your_key to a .env file in this directory.")
    exit(1)

client = Groq(api_key=api_key)

def extract_themes_single_pass(reviews_sample):
    print(f"Extracting themes from a sample of {len(reviews_sample)} highly detailed reviews...")
    
    # Format sample into a readable string
    reviews_text = ""
    for r in reviews_sample:
        reviews_text += f"Rating: {r['Star Rating']} | Review: {r['Review Text']}\n---\n"
        
    prompt = f"""
    You are an expert product manager. Analyze the following representative app reviews.
    Identify the EXACT top 5 overarching themes (e.g., Feature Requests, Bugs & Glitches, Brokerage/Fees, Withdrawal Issues, UI/UX Feedback).
    
    Reviews:
    {reviews_text}
    
    For each of the 5 themes, you MUST provide:
    1. "name": A short 2-4 word title for the theme.
    2. "summary": A concise summary of the issue (under 30 words).
    3. "quote": Extract a realistic, anonymized user quote that represents this theme.
    4. "actionable_recommendation": One concrete, actionable recommendation for the product team.
    
    You MUST output valid JSON only. The JSON must match this exact schema:
    {{
        "themes": [
            {{
                "name": "...",
                "summary": "...",
                "quote": "...",
                "actionable_recommendation": "..."
            }}
        ]
    }}
    """
    
    response = client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model="llama-3.3-70b-versatile",
        temperature=0.1,
        response_format={"type": "json_object"}
    )
    
    return response.choices[0].message.content

if __name__ == "__main__":
    print("--- Starting Phase 3: LLM Orchestrator (Optimized for 1K TPM limit) ---")
    
    reviews = []
    try:
        with open('clean_reviews.csv', 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                reviews.append(row)
    except FileNotFoundError:
        print("ERROR: clean_reviews.csv not found. Run Phase 2 first.")
        exit(1)
        
    print(f"Loaded {len(reviews)} clean reviews.")
    
    # Sort reviews by length (longest first) to get the most detailed feedback
    reviews.sort(key=lambda x: len(x['Review Text']), reverse=True)
    
    # Take top 15 longest reviews to stay safely under the 1000 Tokens Per Minute limit
    sample = reviews[:15]
    
    # Extract
    final_json = extract_themes_single_pass(sample)
    
    # Save Output
    with open('phase3_output.json', 'w', encoding='utf-8') as f:
        f.write(final_json)
        
    print("\nPhase 3 complete! Thematic analysis saved to phase3_output.json.")
